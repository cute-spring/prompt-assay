"""
Ragas轻量级集成扩展模块

提供两种集成模式：
1. RagasLightweight类 - 函数包装器模式，提供精细控制
2. @with_ragas装饰器 - 无侵入式集成模式

特性：
- 按需加载：只有使用时才加载Ragas依赖
- 零侵入性：不修改现有框架核心代码
- 故障隔离：Ragas失败不影响主要测试流程
- 优雅降级：Ragas不可用时自动回退
"""

import importlib
from typing import Optional, Dict, Any, List, Union, Callable
import asyncio
import functools


class RagasLightweight:
    """
    Ragas轻量级集成核心类 - 函数包装器模式
    
    提供Ragas能力的精细控制访问，支持按需加载和错误隔离。
    """
    
    _ragas_available: Optional[bool] = None
    _metrics_cache: Dict[str, Any] = {}
    _debug_mode: bool = False
    
    @classmethod
    def is_available(cls) -> bool:
        """
        检查Ragas是否可用
        
        Returns:
            bool: 如果Ragas已安装返回True，否则返回False
        """
        if cls._ragas_available is None:
            try:
                importlib.import_module('ragas')
                cls._ragas_available = True
                if cls._debug_mode:
                    print("✓ Ragas is available")
            except ImportError:
                cls._ragas_available = False
                if cls._debug_mode:
                    print("✗ Ragas not installed")
        return cls._ragas_available

    @classmethod
    def is_configured(cls) -> bool:
        """检查Ragas运行所需的LLM与Embeddings是否已配置"""
        if not cls.is_available():
            return False
        try:
            import ragas.llms as rl
            import ragas.embeddings as re
            has_llm = getattr(rl, 'llm', None) is not None
            has_embeddings = getattr(re, 'embeddings', None) is not None
            return bool(has_llm and has_embeddings)
        except Exception:
            return False
    
    @classmethod
    def set_debug(cls, enabled: bool = True):
        """启用或禁用调试模式"""
        cls._debug_mode = enabled
    
    @classmethod
    def _import_ragas_metrics(cls):
        if not cls.is_available():
            raise ImportError(
                "Ragas not installed. Please install with: pip install ragas"
            )
        try:
            from ragas.metrics import faithfulness
        except Exception as e:
            raise ImportError(f"Failed to import faithfulness: {e}")
        answer_metric = None
        context_metric = None
        try:
            from ragas.metrics import answer_relevance as _ar
            answer_metric = _ar
        except Exception:
            try:
                from ragas.metrics import answer_relevancy as _ar
                answer_metric = _ar
            except Exception:
                try:
                    from ragas.metrics import ResponseRelevancy as _ar
                    answer_metric = _ar
                except Exception:
                    answer_metric = None
        try:
            from ragas.metrics import context_relevance as _cr
            context_metric = _cr
        except Exception:
            try:
                from ragas.metrics import ContextRelevance as _cr
                context_metric = _cr
            except Exception:
                context_metric = None
        metrics = {
            'faithfulness': faithfulness,
        }
        if answer_metric is not None:
            metrics['answer_relevance'] = answer_metric
            metrics['answer_relevancy'] = answer_metric
        if context_metric is not None:
            metrics['context_relevance'] = context_metric
            metrics['ContextRelevance'] = context_metric
        return metrics
    
    @classmethod
    def get_metric(cls, metric_name: str) -> Any:
        """
        获取指定的Ragas评估指标
        
        Args:
            metric_name: 指标名称 ('faithfulness', 'answer_relevance', 'context_relevance')
            
        Returns:
            Any: Ragas指标实例
            
        Raises:
            ImportError: Ragas未安装时抛出
            ValueError: 不支持的指标名称时抛出
        """
        if not cls.is_available():
            raise ImportError("Ragas not installed. Run: pip install ragas")
        
        if metric_name not in cls._metrics_cache:
            metrics_map = cls._import_ragas_metrics()
            key = metric_name
            if key not in metrics_map:
                # 尝试同义名
                aliases = {
                    'answer_relevance': ['answer_relevancy', 'ResponseRelevancy'],
                    'context_relevance': ['ContextRelevance'],
                    'faithfulness': ['Faithfulness'],
                }
                for alt in aliases.get(metric_name, []):
                    if alt in metrics_map:
                        key = alt
                        break
            if key not in metrics_map:
                raise ValueError(
                    f"Unknown metric: {metric_name}. "
                    f"Available metrics: {list(metrics_map.keys())}"
                )
            obj = metrics_map[key]
            # 某些指标为类方法，某些需要实例化
            try:
                import inspect as _inspect
                asig = None
                if hasattr(obj, 'single_turn_ascore'):
                    asig = _inspect.signature(getattr(obj, 'single_turn_ascore'))
                elif hasattr(obj, 'single_turn_score'):
                    asig = _inspect.signature(getattr(obj, 'single_turn_score'))
                needs_instance = bool(asig and 'self' in [p.name for p in asig.parameters.values()][:1])
            except Exception:
                needs_instance = False
            cls._metrics_cache[metric_name] = obj() if needs_instance else obj
            if cls._debug_mode:
                print(f"✓ Loaded Ragas metric: {metric_name}")
        return cls._metrics_cache[metric_name]
    
    @classmethod
    def get_available_metrics(cls) -> List[str]:
        """获取所有可用的Ragas指标名称"""
        if not cls.is_available():
            return []
        
        metrics_map = cls._import_ragas_metrics()
        return list(metrics_map.keys())
    
    @classmethod
    async def evaluate_single(
        cls,
        metric_name: str,
        question: str,
        answer: str,
        context: Optional[str] = None,
        **kwargs
    ) -> float:
        """
        执行单一Ragas指标评估
        
        Args:
            metric_name: 要使用的指标名称
            question: 用户输入的问题
            answer: LLM生成的回答
            context: 可选的上下文信息
            **kwargs: 额外的评估参数
            
        Returns:
            float: 评估得分 (0.0-1.0)，失败时返回0.0
        """
        if not cls.is_available():
            if cls._debug_mode:
                print("✗ Ragas not available, returning default score 0.0")
            return 0.0
        
        try:
            metric = cls.get_metric(metric_name)
            
            try:
                from ragas.dataset_schema import SingleTurnSample
            except Exception as e:
                if cls._debug_mode:
                    print(f"✗ Failed to import SingleTurnSample: {e}")
                return 0.0
            sample = SingleTurnSample(
                user_input=question,
                response=answer,
                reference_contexts=[context] if context else None,
                retrieved_contexts=[context] if context else None,
            )
            scorer = None
            if hasattr(metric, 'single_turn_score'):
                scorer = getattr(metric, 'single_turn_score')
            elif hasattr(metric, 'single_turn_ascore'):
                scorer = getattr(metric, 'single_turn_ascore')
            else:
                return 0.0
            result = scorer(sample)
            try:
                import inspect as _inspect
                if _inspect.isawaitable(result):
                    result = await result
            except Exception:
                pass
            score = result
            
            if cls._debug_mode:
                print(f"✓ {metric_name} score: {score:.3f}")
            
            return float(score)
            
        except Exception as e:
            if cls._debug_mode:
                print(f"✗ {metric_name} evaluation failed: {e}")
            return 0.0
    
    @classmethod
    async def evaluate_multiple(
        cls,
        metric_names: List[str],
        question: str,
        answer: str,
        context: Optional[str] = None,
        **kwargs
    ) -> Dict[str, float]:
        """
        执行多个Ragas指标评估
        
        Args:
            metric_names: 要使用的指标名称列表
            question: 用户输入的问题
            answer: LLM生成的回答
            context: 可选的上下文信息
            **kwargs: 额外的评估参数
            
        Returns:
            Dict[str, float]: 各个指标的评估得分
        """
        results = {}
        for metric_name in metric_names:
            score = await cls.evaluate_single(
                metric_name, question, answer, context, **kwargs
            )
            results[metric_name] = score
        return results


def with_ragas(
    metrics: Union[str, List[str]],
    threshold: float = 0.7,
    enabled: bool = True
):
    """
    装饰器：为现有测试函数添加Ragas评估能力
    
    Args:
        metrics: 要使用的指标名称或列表
        threshold: 通过阈值 (0.0-1.0)
        enabled: 是否启用Ragas评估
    
    Returns:
        Callable: 装饰器函数
    """
    if isinstance(metrics, str):
        metrics = [metrics]
    
    def decorator(func):
        @functools.wraps(func)
        async def wrapper(*args, **kwargs):
            # 先执行原有函数
            original_result = await func(*args, **kwargs)
            
            # 如果启用Ragas并且Ragas可用
            if enabled and RagasLightweight.is_available():
                try:
                    # 尝试从参数中提取评估数据
                    question = kwargs.get('user_input', kwargs.get('question', ''))
                    answer = kwargs.get('response', kwargs.get('answer', ''))
                    
                    if isinstance(original_result, dict):
                        answer = original_result.get('answer', answer)
                    
                    context = kwargs.get('context', kwargs.get('context_data', ''))
                    
                    if question and answer:
                        ragas_results = {}
                        
                        for metric in metrics:
                            score = await RagasLightweight.evaluate_single(
                                metric, question, answer, context
                            )
                            ragas_results[f'ragas_{metric}'] = score
                            ragas_results[f'ragas_{metric}_pass'] = score >= threshold
                        
                        # 将Ragas结果合并到原有结果中
                        if isinstance(original_result, dict):
                            original_result.update(ragas_results)
                        else:
                            # 如果原有结果不是字典，创建新字典
                            original_result = {
                                'original_result': original_result,
                                **ragas_results
                            }
                    
                except Exception as e:
                    if RagasLightweight._debug_mode:
                        print(f"✗ Ragas装饰器执行失败: {e}")
                    # 失败时继续返回原有结果
            
            return original_result
        
        return wrapper
    
    return decorator


# 导出常用指标名称常量
FAITHFULNESS = 'faithfulness'
ANSWER_RELEVANCE = 'answer_relevance'
CONTEXT_RELEVANCE = 'context_relevance'

# 导出常用函数
get_metric = RagasLightweight.get_metric
evaluate_single = RagasLightweight.evaluate_single
evaluate_multiple = RagasLightweight.evaluate_multiple
is_available = RagasLightweight.is_available
set_debug = RagasLightweight.set_debug
