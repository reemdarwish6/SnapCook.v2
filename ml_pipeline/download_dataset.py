"""
Downloads pre-labelled food detection dataset from Roboflow Universe.
This gives you a labelled dataset without manual annotation.
"""

from roboflow import Roboflow

def download():
    rf = Roboflow(api_key="YOUR_ROBOFLOW_API_KEY")

    # Search roboflow.com/universe for "food detection" and pick a dataset.
    # Example using a common food detection dataset:
    project = rf.workspace("YOUR_WORKSPACE").project("YOUR_PROJECT")
    dataset = project.version(1).download("yolov8")

    print("Dataset downloaded. Update data.yaml path and run train.py")

if __name__ == "__main__":
    download()