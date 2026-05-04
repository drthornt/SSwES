DIAGRAM_SRC := diagrams/uml-overview.mmd diagrams/dogma-manufacturing.mmd
SVG_FILES := $(DIAGRAM_SRC:.mmd=.svg)
PNG_FILES := $(DIAGRAM_SRC:.mmd=.png)

.PHONY: all diagrams clean
all: diagrams

diagrams: $(SVG_FILES) $(PNG_FILES)

%.svg: %.mmd
	@echo "Generating $@ from $<"
	@mmdc -i "$<" -o "$@"

%.png: %.mmd
	@echo "Generating $@ from $<"
	@mmdc -i "$<" -o "$@"

clean:
	@rm -f $(SVG_FILES) $(PNG_FILES)

help:
	@echo "Makefile targets:"
	@echo "  make diagrams   - generate SVG and PNG files from Mermaid sources"
	@echo "  make clean      - remove generated diagram files"
	@echo "Requires: mermaid-cli (mmdc) installed on PATH."
