# MLOps Rolling Mean Pipeline

## Local Run Instructions

Install dependencies:

```bash
pip install -r requirements.txt
```

Run the pipeline:

```bash
python run.py \
  --input data.csv \
  --config config.yaml \
  --output metrics.json \
  --log-file run.log
```

---

## Docker Build

```bash
docker build -t mlops-pipeline .
```

---

## Docker Run

```bash
docker run --rm mlops-pipeline
```

---

## Example metrics.json

```json
{
    "version": "v1",
    "rows_processed": 10000,
    "metric": "signal_rate",
    "value": 0.4989,
    "latency_ms": 24,
    "seed": 42,
    "status": "success"
}
```
