import boto3
import json
import os

textract = boto3.client('textract')
sns_topic_arn = os.environ['SNS_TOPIC_ARN']
print('sns_topic_arn-',sns_topic_arn)

role_arn = os.environ['ROLE_ARN']
print('role_arn-',role_arn)


def lambda_handler(event, context):
    for record in event['Records']:
        body = json.loads(record['body'])
        bucket = body['bucket']
        print('bucket-',bucket)
        key = body['key']
        print('key-',key)

        response = textract.start_document_text_detection(
            DocumentLocation={'S3Object': {'Bucket': bucket, 'Name': key}},
            NotificationChannel={
                'SNSTopicArn': sns_topic_arn,
                'RoleArn': role_arn
            }
        )
        print('start_document_text_detection -response is \n',response)

        print(f"Started Textract job for {key}: {response['JobId']}")

    return {
        'statusCode': 200,
        'body': 'Textract jobs started'
    }
