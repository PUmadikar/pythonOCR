import boto3
import json
import os
from datetime import datetime , timezone

textract = boto3.client('textract')
s3 = boto3.client('s3')

output_bucket = os.environ['OUTPUT_BUCKET_NAME']
print('output_bucket-',output_bucket)

def lambda_handler(event, context):
    message = json.loads(event['Records'][0]['Sns']['Message'])

    job_id = message['JobId']
    status = message['Status']

    if status != 'SUCCEEDED':
        print(f"Textract job {job_id} failed: {status}")
        return

    next_token = None
    lines = []

    while True:
        if next_token:
            response = textract.get_document_text_detection(JobId=job_id, NextToken=next_token)
        else:
            response = textract.get_document_text_detection(JobId=job_id)
        print('get_document_text_detection - response is - \n',response)

        blocks = response['Blocks']
        lines.extend([block['Text'] for block in blocks if block['BlockType'] == 'LINE'])

        next_token = response.get('NextToken')
        if not next_token:
            break

    text_output = "\n".join(lines)
    timestamp = datetime.now(timezone.utc).isoformat().replace(":", "-")
    output_key = f"textract-output/{job_id}_{timestamp}.txt"
    

    s3.put_object(
        Bucket=output_bucket,
        Key=output_key,
        Body=text_output.encode('utf-8')
    )

    print(f"Job {job_id} completed. Output saved to {output_bucket}/{output_key}")

    return {
        'statusCode': 200,
        'body': f"Processed Textract job {job_id}, output saved to {output_key}."
    }
