import argparse
import boto3
import logging
import os
from botocore.exceptions import ClientError

# Setup logging
logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

# AWS Clients
s3 = boto3.client('s3')
cloudwatch = boto3.client('cloudwatch')

BUCKET_NAME = "acharyadistributedbucket"
NAMESPACE = "S3UploadsMetrics"


class S3CapabilityCloudWatch:
    def __init__(self, function):
        self.function = function

    """
        This is the main function that processes the requested function.
        Ensure that the function name matches to the requests
        
        To write/upload:
             python3 s3_capability_cloud_watch.py -f read_from_s3
        To read/download:
            python3 s3_capability_cloud_watch.py -f read_from_s3
            
        Permissions Required:
            1) CloudWatchFullAccess
            2) AmazonS3FullAccess
        
    """

    def process(self):
        if self.function == "upload_to_s3":
            self.upload_to_s3()
        elif self.function == "read_from_s3":
            self.read_from_s3()
        else:
            logger.error("Function not supported {}".format(self.function))

    """
        Upload file to S3 and record the metrics via Cloud watch
    """

    def upload_to_s3(self, object_name=None):
        file_path = "randomfile.txt"

        if not os.path.exists(file_path):
            logger.error("File path not exist {}".format(file_path))
            return

        if object_name is None:
            object_name = os.path.basename(file_path)

        try:
            s3.upload_file(file_path, BUCKET_NAME, object_name)
            logger.info("Success in upload ")

            # Push metrics to CloudWatch
            self._publish_metric("FileUploadCount", 1, "Count")

        except ClientError as e:
            logger.error(" Error uploading {}".format(e))

    """
        Downloads a file from S3
    """

    def read_from_s3(self):
        s3_key = "randomfile.txt"
        local_path = "downloaded_file.txt"

        try:
            s3.download_file(BUCKET_NAME, s3_key, local_path)
            logger.info("Download Success")

        except Exception as e:
            logger.error("Error downloading {}".format(e))

    """
        Push log / custom metric to cloudwatch
    """

    def _publish_metric(self, metric_name, value, unit):
        try:
            cloudwatch.put_metric_data(
                Namespace=NAMESPACE,
                MetricData=[
                    {
                        # tracking metric name for the operation
                        'MetricName': metric_name,
                        # You can add custom dimensions in the cloudwatch, up to 10 max in a given metric
                        'Dimensions': [
                            {'Name': 'BucketName', 'Value': BUCKET_NAME}
                        ],
                        'Unit': unit,
                        # measurement of the metric Ex. Bytes (Filesize),
                        # Time (throughput/processing), %, None
                        'Value': value  # the amount related to the unit
                    }
                ]
            )
            logger.info("Pushed metric name {}, {}, {} to cloudwatch at {}.".format(
                metric_name, value, unit, metric_name, NAMESPACE
            ))
        except Exception as e:
            logger.error("Error occurred in push {}".format(e))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="S3 Capability to read, write, and log metrics to CloudWatch.")
    parser.add_argument(
        "-f", "--function_name",
        action="store",
        required=True,
        help="Function to execute: upload_to_s3 or read_from_s3"
    )

    args = parser.parse_args()
    s3_handler = S3CapabilityCloudWatch(args.function_name)
    s3_handler.process()
