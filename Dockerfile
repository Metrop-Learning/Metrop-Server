FROM condaforge/miniforge3:latest

# Git install
RUN apt-get update && apt-get install -y --no-install-recommends git unzip \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# CONDA and DEPENDENCIES /// DO NOT TOUCH ///
RUN conda create --strict-channel-priority -c conda-forge -n ox -y \
        osmnx geopandas psycopg2 sqlalchemy \
    && /opt/conda/envs/ox/bin/pip install --no-cache-dir \
        fastapi "uvicorn[standard]" debugpy pugsql SPARQLWrapper

ENV PATH="/opt/conda/envs/ox/bin:$PATH" \
    PYTHONUNBUFFERED=1

# Clone repos
RUN git clone https://github.com/Metrop-Learning/Metrop.git ./views/main && \
    git clone https://github.com/Metrop-Learning/metrop-learning.github.io.git ./views/landing && \
    git clone https://github.com/Metrop-Learning/metrop.geo.database.git    ./data/geo     && \
    git clone https://github.com/Metrop-Learning/metrop.quiz.database.git    ./data/quiz

# Copy local code
COPY . .

EXPOSE 3000

# Entry point: uvicorn. /!\ -> main:app = FastAPI instance in main.py
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "3000"]