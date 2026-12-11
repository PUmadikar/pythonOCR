+import boto3
import json
import os

sqs = boto3.client('sqs')
queue_url = os.environ['SQS_QUEUE_URL']

def lambda_handler(event, context):
    for record in event['Records']:
        bucket = record['s3']['bucket']['name']
        print('bucket-',bucket)

        key = record['s3']['object']['key']
        print('key-',key)

        if not key.lower().endswith('.pdf'):
            continue

        message = {
            'bucket': bucket,
            'key': key
        }

        sqs.send_message(
            QueueUrl=queue_url,
            MessageBody=json.dumps(message)
        )

    return {
        'statusCode': 200,
        'body': 'Messages sent to SQS'
    }
