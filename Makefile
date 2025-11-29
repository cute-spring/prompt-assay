# Sphinx文档生成Makefile

.PHONY: help clean html dirhtml singlehtml pickle json htmlhelp qthelp devhelp epub latex latexpdf text man changes linkcheck doctest coverage

# 帮助信息
help:
	@echo "Please use \`make <target>' where <target> is one of"
	@echo "  html       to make standalone HTML files"
	@echo "  dirhtml    to make HTML files named index.html in directories"
	@echo "  singlehtml to make a single large HTML file"
	@echo "  pickle     to make pickle files"
	@echo "  json       to make JSON files"
	@echo "  htmlhelp   to make HTML files and a HTML help project"
	@echo "  qthelp     to make a Qt help project"
	@echo "  devhelp    to make a Devhelp project"
	@echo "  epub       to make an epub"
	@echo "  latex      to make LaTeX files"
	@echo "  latexpdf   to make LaTeX files and run them through pdflatex"
	@echo "  text       to make text files"
	@echo "  man        to make manual pages"
	@echo "  changes    to make an overview of all changed/added/deprecated items"
	@echo "  linkcheck  to check all external links for integrity"
	@echo "  doctest    to run all doctests embedded in the documentation"
	@echo "  coverage   to run coverage check of the documentation"

# 清理构建文件
clean:
	rm -rf docs/build/*

# HTML构建
html:
	sphinx-build -b html docs/source/source docs/build/html
	@echo "Build finished. The HTML pages are in docs/build/html."

# 其他构建目标
dirhtml:
	sphinx-build -b dirhtml docs/source/source docs/build/dirhtml
	@echo "Build finished. The HTML pages are in docs/build/dirhtml."

singlehtml:
	sphinx-build -b singlehtml docs/source/source docs/build/singlehtml
	@echo "Build finished. The HTML page is in docs/build/singlehtml."

pickle:
	sphinx-build -b pickle docs/source/source docs/build/pickle
	@echo "Build finished; now you can process the pickle files."

json:
	sphinx-build -b json docs/source/source docs/build/json
	@echo "Build finished; now you can process the JSON files."

htmlhelp:
	sphinx-build -b htmlhelp docs/source/source docs/build/htmlhelp
	@echo "Build finished; now you can run HTML Help Workshop with the .hhp file."

qthelp:
	sphinx-build -b qthelp docs/source/source docs/build/qthelp
	@echo "Build finished; now you can run Qt's collection generator."

devhelp:
	sphinx-build -b devhelp docs/source/source docs/build/devhelp
	@echo "Build finished."

epub:
	sphinx-build -b epub docs/source/source docs/build/epub
	@echo "Build finished. The epub file is in docs/build/epub."

latex:
	sphinx-build -b latex docs/source/source docs/build/latex
	@echo "Build finished; the LaTeX files are in docs/build/latex."

latexpdf:
	sphinx-build -b latex docs/source/source docs/build/latex
	@echo "Running LaTeX files through pdflatex..."
	cd docs/build/latex && pdflatex LLMTestingFramework.tex
	cd docs/build/latex && pdflatex LLMTestingFramework.tex
	@echo "pdflatex finished; the PDF file is in docs/build/latex."

text:
	sphinx-build -b text docs/source/source docs/build/text
	@echo "Build finished. The text files are in docs/build/text."

man:
	sphinx-build -b man docs/source/source docs/build/man
	@echo "Build finished. The manual pages are in docs/build/man."

changes:
	sphinx-build -b changes docs/source/source docs/build/changes
	@echo "The overview file is in docs/build/changes."

linkcheck:
	sphinx-build -b linkcheck docs/source/source docs/build/linkcheck
	@echo "Link check complete; check the output in docs/build/linkcheck/output.txt."

doctest:
	sphinx-build -b doctest docs/source/source docs/build/doctest
	@echo "Testing of doctests in the sources finished, look at the results in docs/build/doctest/output.txt."

coverage:
	sphinx-build -b coverage docs/source/source docs/build/coverage
	@echo "Testing of coverage finished, look at the results in docs/build/coverage/python.txt."

# 开发模式：自动重建
auto:
	sphinx-autobuild docs/source/source docs/build/html --port 8000 --open-browser

# Docker构建
docker-docs:
	docker build -t llm-docs .
	docker run -p 8000:8000 -v $(pwd)/docs/build:/app/docs/build llm-docs make html