VENV := .venv
PYTHON := $(VENV)/bin/python3

.PHONY: contact clean

$(VENV)/bin/activate: requirements.txt
	python3 -m venv $(VENV)
	$(VENV)/bin/pip install --quiet --upgrade pip
	$(VENV)/bin/pip install --quiet -r requirements.txt
	touch $(VENV)/bin/activate

contact: $(VENV)/bin/activate
	$(PYTHON) generate_qr.py

clean:
	rm -f contact_qr.png
