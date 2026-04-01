import boto3

textract = boto3.client('textract', region_name='us-east-1')

def extract_questions_from_pdf(s3_bucket: str, s3_key: str) -> list:
    response = textract.detect_document_text(
        Document={'S3Object': {'Bucket': s3_bucket, 'Name': s3_key}}
    )

    lines = [block['Text'] for block in response['Blocks']
             if block['BlockType'] == 'LINE']

    questions = []
    for i, line in enumerate(lines):
        if line.strip().endswith('?') or (len(line) > 20 and line[0].isupper()):
            questions.append({
                'question_id': f'Q-{str(i+1).zfill(3)}',
                'question_text': line.strip()
            })

    return questions