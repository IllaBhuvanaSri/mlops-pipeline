import argparse
import logging
import yaml
import os
import pandas as pd
import time
import json
try:
  start_time = time.time()
  parser=argparse.ArgumentParser()

  parser.add_argument('--input')
  parser.add_argument("--config")
  parser.add_argument("--output")
  parser.add_argument("--log-file")

  args=parser.parse_args()

  logging.basicConfig(filename=args.log_file, level=logging.INFO, format="%(asctime)s:%(levelname)s:%(message)s")

  logging.info("Job start")

  #load the config
  try:
    with open(args.config,'r') as f:
      config = yaml.safe_load(f)
  except Exception as e:
    raise ValueError(f"Invalid config structure: {e}")

  required_fields =['seed','window','version']

  for field in required_fields:
    if field not in config:
      raise ValueError(f"Missing config field:{field}")

  logging.info(f"Config loaded successfully:" f"seed={config['seed']}," f"window={config['window']}," f"version={config['version']}")

  # Validate input file exists
  if not os.path.exists(args.input):
    raise FileNotFoundError(f"Input file not found: {args.input}")

  #Load dataset
  try:
    df=pd.read_csv(args.input)
  except Exception as e:
    raise ValueError(f"Invalid CSV format: {e}")

  #Validate dataset is not empty
  if df.empty:
    raise ValueError("Dataset is empty")

  #Validate close column exists
  if "close" not in df.columns:
    raise ValueError("Missing required column: close")

  logging.info(f"Rows loaded: {len(df)}")

  window=config['window']

  df['rolling_mean']=df['close'].rolling(window=window).mean()

  logging.info("Rolling mean calculated")

  df["signal"] = (df['close']>df["rolling_mean"]).astype(int)

  logging.info("Signal generation completed")

  signal_rate=float(df["signal"].mean())

  rows_processed=len(df)

  latency_ms=int((time.time()-start_time)*1000)

  metrics={
      "version": config['version'],
      "rows_processed": rows_processed,
      "metric": "signal_rate",
      "value": round(signal_rate, 4),
      "latency_ms": latency_ms,
      "seed": config["seed"],
      "status": "success"
  }
  logging.info(f"Metrics summary: {metrics}")

  with open(args.output,'w') as f:
    json.dump(metrics, f, indent=4)
  print(json.dumps(metrics,indent=4))

  logging.info("Job ended with status: success")

except Exception as e:
  error_metrics ={
      "version": "v1",
      "status": "error",
      "error_message": str(e)
  }
  with open(args.output,'w') as f:
    json.dump(error_metrics, f, indent=4)
  
  print(json.dumps(error_metrics,indent=4))

  logging.exception(e)


  logging.info('Job ended with status: error')
