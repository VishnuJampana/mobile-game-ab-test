PY ?= python3
export PYTHONPATH := src
DATA_URL := https://raw.githubusercontent.com/robguilarr/ab_testing_cookie_cats/main/datasets/cookie_cats.csv

.PHONY: data run sample test

data:       ## download the Cookie Cats file into data/raw/
	curl -L -o data/raw/cookie_cats.csv $(DATA_URL)

run:        ## run on the real data
	$(PY) -m abtest

sample:     ## run on SYNTHETIC test data (results go to outputs/_sample/)
	$(PY) -m abtest --sample

test:
	$(PY) -m pytest -q
