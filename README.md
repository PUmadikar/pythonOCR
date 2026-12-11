# pythonOCR – Serverless PDF Text Extraction Pipeline

Event-driven AWS architecture that extracts text from PDF files using **Amazon Textract** with proper decoupling via SQS and SNS.

---

## Architecture Overview

```
S3 (PDF Upload)
    ↓
Lambda 1: s3_SQS_Sender
    ↓
SQS Queue
    ↓
Lambda 2: SQS_start_Textract_Job
    ↓
Amazon Textract (Async)
    ↓
SNS Topic (Job Completion)
    ↓
Lambda 3: SNS_GetTextract_Results
    ↓
S3 (Output .txt file)
```

---

## Key Points

- **Fully Serverless** – No servers or polling loops in Lambda
- **Decoupled** – Uses SQS + SNS for reliable, scalable processing
- **Async Textract** – Uses `NotificationChannel` instead of polling
- **PDF Filter** – Only processes files ending with `.pdf`
- **Environment Variables** – No hardcoded values
- **Clean Output** – Saves extracted text as `.txt` with timestamp

---

## Lambda Functions

| File | Trigger | Responsibility |
|------|---------|----------------|
| `s3_SQS_Sender.py` | S3 Event | Filters PDF uploads and sends message to SQS |
| `SQS_start_Textract_Job.py` | SQS | Starts asynchronous Textract job with SNS notification |
| `SNS_GetTextract_Results.py` | SNS | Fetches Textract results and saves `.txt` to output S3 bucket |

---

## Required Environment Variables

| Lambda | Environment Variable | Description |
|--------|----------------------|-------------|
| `s3_SQS_Sender` | `SQS_QUEUE_URL` | URL of the SQS queue |
| `SQS_start_Textract_Job` | `SNS_TOPIC_ARN` | ARN of the SNS topic for Textract notifications |
| `SQS_start_Textract_Job` | `ROLE_ARN` | IAM Role ARN that Textract can assume to publish to SNS |
| `SNS_GetTextract_Results` | `OUTPUT_BUCKET_NAME` | S3 bucket where extracted text files will be stored |

---

## IAM Permissions (Minimum)

- **s3_SQS_Sender**: `s3:GetObject`, `sqs:SendMessage`
- **SQS_start_Textract_Job**: `sqs:ReceiveMessage`, `sqs:DeleteMessage`, `textract:StartDocumentTextDetection`
- **SNS_GetTextract_Results**: `textract:GetDocumentTextDetection`, `s3:PutObject`
- **Textract Service Role**: Permission to publish to the SNS topic

---

## Output Example

```
s3://your-output-bucket/textract-output/<JobId>_<timestamp>.txt
```

---

## Benefits of This Design

- No long-running polling inside Lambda (avoids timeout issues)
- Better scalability and retry handling via SQS
- Clear separation of concerns
- Easy to extend (add DLQ, monitoring, multi-language, etc.)

