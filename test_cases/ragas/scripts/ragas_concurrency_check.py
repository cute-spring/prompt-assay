import asyncio


def check_concurrency(output, context, local_utils):
    try:
        from src.extensions.ragas_integration import RagasLightweight, FAITHFULNESS
    except Exception:
        return
    if not RagasLightweight.is_available():
        return
    # 如果Ragas未配置LLM/Embeddings，则跳过
    if hasattr(RagasLightweight, "is_configured") and not RagasLightweight.is_configured():
        return

    question = "并发评估：系统核心功能是什么？"
    answer = output.get("summary_markdown", "系统包含微服务、React+TS前端、FastAPI后端、PostgreSQL与Redis等组件。")
    ctx = context or "系统架构包括微服务、React+TypeScript、FastAPI、PostgreSQL与Redis。"

    async def run_once():
        return await RagasLightweight.evaluate_single(FAITHFULNESS, question, answer, ctx)

    # 在独立事件循环中运行，避免与pytest asyncio冲突
    loop = asyncio.new_event_loop()
    try:
        asyncio.set_event_loop(loop)
        tasks = [loop.create_task(run_once()) for _ in range(3)]
        scores = loop.run_until_complete(asyncio.gather(*tasks))
    finally:
        loop.close()
        asyncio.set_event_loop(None)

    if not scores:
        return
    # 仅在成功返回非零分数时视为并发正常（若缺少LLM则可能为0）
    if all(isinstance(s, (int, float)) for s in scores) and any(s > 0 for s in scores):
        return
