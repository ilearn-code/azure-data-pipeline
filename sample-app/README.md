# Sample Application

This tiny application creates a CSV file that you can upload to the `source-data` container in Azure Storage.

## What it does

- Generates a CSV with columns: `id`, `name`, `value`
- Writes the file to `output/sample-data.csv` by default
- Uses only Python's standard library

## Run it

```bash
cd sample-app
python generate_sample_csv.py
```

Optional arguments:

```bash
python generate_sample_csv.py --rows 10 --output output/custom-data.csv
```

## Upload to Azure Storage

After running the script, upload the generated file to the `source-data` container:

- `sample-app/output/sample-data.csv`

## Example CSV output

```csv
id,name,value
1,Product A,100
2,Product B,200
3,Product C,300
```
