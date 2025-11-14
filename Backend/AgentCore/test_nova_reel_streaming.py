import boto3
import base64
import os
import json

os.environ["AWS_PROFILE"] = os.getenv("AWS_PROFILE", "clarivate-lscs-scratch")
REGION = "us-east-1"

def image_to_base64(image_path: str):
    """Helper function which converts an image file to a base64 encoded string."""
    with open(image_path, "rb") as image_file:
        encoded_string = base64.b64encode(image_file.read())
    return encoded_string.decode("utf-8")

AWS_REGION = "us-east-1"
MODEL_ID = "amazon.nova-reel-v1:1"  # Or the latest version
S3_DESTINATION_BUCKET = "s3://test-videos-of-bedrock" # Replace with your S3 bucket

# Path to your input image
input_image_path = "output_images/testimage.jpg" 
encoded_image = image_to_base64(input_image_path)

# Define your text prompt to animate the image
text_prompt = "A serene landscape with a gentle breeze blowing through the trees."

client = boto3.client("bedrock-runtime", region_name=AWS_REGION)

response = client.invoke_model_with_response_stream(
    modelId=MODEL_ID,
    body=json.dumps({
        "text": text_prompt,
        #"image": encoded_image,
        "outputConfig": {
            "s3Uri": S3_DESTINATION_BUCKET
        }
    }),
    contentType="application/json",
    accept="application/json"
)

# Process the response to get the job ID and monitor status
# (Further code would be needed to poll for job completion and retrieve the video from S3)
print(response) 