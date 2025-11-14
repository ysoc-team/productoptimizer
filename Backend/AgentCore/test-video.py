import os
import time
import uuid
import base64
import boto3
import json

# Set your AWS region and other constants
os.environ["AWS_PROFILE"] = os.getenv("AWS_PROFILE", "clarivate-lscs-scratch") 
AWS_REGION = "us-east-1"  # adjust to where Nova Reel is available
MODEL_ID = "amazon.nova-reel-v1:1"
# S3 bucket and prefix where the output will go
S3_BUCKET = "test-videos-of-bedrock"
S3_PREFIX = "nova_reel_videos/"

# Helper: read image to base64
def image_to_base64(image_path: str) -> str:
    with open(image_path, "rb") as f:
        return base64.b64encode(f.read()).decode("utf-8")

def generate_video_from_image(
    image_path: str,
    prompt: str = "Showcase this product with smooth camera movement",
    duration_seconds: int = 6,
) -> dict:
    """
    Launch a Nova Reel async job to generate a video from image + prompt.
    Returns metadata including invocationArn, and later you poll to fetch result.
    """
    # Validate duration is multiple of 6
    if duration_seconds % 6 != 0:
        raise ValueError("duration must be a multiple of 6 seconds")

    # Prepare the image data
    image_b64 = image_to_base64(image_path)

    # Prepare the modelInput payload
    # We use single-shot mode (TEXT + image)
    model_input = {
        "taskType": "TEXT_TO_VIDEO",  # or "TEXT_VIDEO" depending on version
        "textToVideoParams": {
            "text": prompt,
            "images": [
                {
                    "format": "png",
                    "source": {
                        "bytes": image_b64
                    }
                }
            ]
        },
        "videoGenerationConfig": {
            "durationSeconds": duration_seconds,
            "fps": 24,
            "dimension": "1280x720",
            "seed": 0
        }
    }

    # Prepare output location config (S3)
    outputDataConfig = {
        "s3OutputDataConfig": {
            "s3Uri": f"s3://{S3_BUCKET}/{S3_PREFIX}"
        }
    }

    # Create Bedrock client
    bedrock = boto3.client("bedrock-runtime", region_name=AWS_REGION)

    # Start async invocation
    resp = bedrock.start_async_invoke(
        modelId=MODEL_ID,
        modelInput=model_input,
        outputDataConfig=outputDataConfig
    )

    invocation_arn = resp["invocationArn"]
    print("Invocation ARN:", invocation_arn)

    return {
        "invocation_arn": invocation_arn,
        "s3_output_prefix": f"{S3_PREFIX}{invocation_arn.split('/')[-1]}"
    }


def wait_for_completion(invocation_arn: str, poll_interval: int = 10, timeout: int = 600) -> dict:
    """
    Poll the async invocation until it's done.
    Returns the get_async_invoke response.
    """
    bedrock = boto3.client("bedrock-runtime", region_name=AWS_REGION)
    elapsed = 0

    while elapsed < timeout:
        resp = bedrock.get_async_invoke(invocationArn=invocation_arn)
        status = resp.get("status")
        print("Status:", status)
        if status in ("Completed", "Failed"):
            return resp
        time.sleep(poll_interval)
        elapsed += poll_interval

    raise TimeoutError("Nova Reel job did not complete in time")


def download_video_from_s3(s3_key_prefix: str, local_path: str):
    """
    Given the S3 prefix (folder) where the video was placed (for that invocation),
    download the `output.mp4` file to local_path.
    """
    import boto3
    s3 = boto3.client("s3", region_name=AWS_REGION)

    key = f"{s3_key_prefix}/output.mp4"
    print("Downloading from S3:", S3_BUCKET, key)
    os.makedirs(os.path.dirname(local_path), exist_ok=True)

    s3.download_file(S3_BUCKET, key, local_path)
    print("Downloaded to:", local_path)
    return local_path


if __name__ == "__main__":
    # Example usage
    image_path = "output_images/titan_transformed_fad758a3.png"
    prompt = "A rotating product shot in a studio, camera slowly orbiting"
    duration = 6

    launch_meta = generate_video_from_image(image_path, prompt, duration)
    invocation_arn = launch_meta["invocation_arn"]
    prefix = launch_meta["s3_output_prefix"]

    status_resp = wait_for_completion(invocation_arn, poll_interval=15, timeout=300)
    if status_resp.get("status") == "Completed":
        local_out = os.path.join("output_videos", f"nova_{uuid.uuid4().hex[:8]}.mp4")
        download_video_from_s3(prefix, local_out)
        print("Video ready:", local_out)
    else:
        print("Video generation failed. Details:", status_resp)
