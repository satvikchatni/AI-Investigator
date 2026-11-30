#starts with python 3.14 environment
FROM python:3.14-slim 

#set /ai-investigator as the working dir
WORKDIR /ai-investigator


#installs uv into the containers python env
RUN  pip install --no-cache-dir uv

#copies the dependency files
COPY pyproject.toml uv.lock ./

#creates a .venv file and installs prod deps there
#--frozen uses exact versions used in uv.lock and --no-dev  skips dev only deps like pytest
RUN  uv sync --frozen --no-dev --no-cache

#copies the rest of the project
COPY target-app .

#to launch uvicorn on 0.0.0.0
CMD uv run --no-sync uvicorn app.main:app --host 0.0.0.0 --port 8000
