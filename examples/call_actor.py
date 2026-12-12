"""Run the deployed Actor with apify-client (works with 2.x dicts and 3.x models).

APIFY_TOKEN=... python examples/call_actor.py <username>/us-healthcare-hipaa-ftc-guard
"""
import os
import sys

from apify_client import ApifyClient


def field(run, snake: str, camel: str):
    return run[camel] if isinstance(run, dict) else getattr(run, snake)


client = ApifyClient(os.environ["APIFY_TOKEN"])
run = client.actor(sys.argv[1]).call(run_input={'text': 'Thanks! Get 20% off for a 5-star review.', 'context': 'marketing'})
for item in client.dataset(field(run, "default_dataset_id", "defaultDatasetId")).iterate_items():
    print(item)
