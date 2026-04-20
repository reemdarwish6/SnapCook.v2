"""
Downloads all three source datasets from Roboflow Universe
in YOLOv8 format into separate folders ready for merging.
"""

from roboflow import Roboflow
import os

# Replace with your actual Roboflow API key
API_KEY = "khhrtDBxUkmNbNAdpzMy"

def download_all():
    rf = Roboflow(api_key=API_KEY)
    os.makedirs("raw_datasets", exist_ok=True)

    print("Downloading Dataset 1: Food Ingredients Detection...")
    dataset1 = rf.workspace("nutrilens-qvsz6") \
                 .project("food-ingredients-detection-nxe34") \
                 .version(3) \
                 .download("yolov8", location="raw_datasets/food_ingredients")
    print("Dataset 1 done.\n")

    print("Downloading Dataset 2: Freshness Fruits and Vegetables...")
    dataset2 = rf.workspace("college-74jj5") \
                 .project("freshness-fruits-and-vegetables") \
                 .version(7) \
                 .download("yolov8", location="raw_datasets/freshness")
    print("Dataset 2 done.\n")

    print("Downloading Dataset 3: Grocery Products Detection...")
    dataset3 = rf.workspace("innopolis-university-5kqay") \
                 .project("grocery-products-detection") \
                 .version(5) \
                 .download("yolov8", location="raw_datasets/grocery")
    print("Dataset 3 done.\n")

    print("All datasets downloaded to ml_pipeline/raw_datasets/")
    print("Now run: python merge_datasets.py")


if __name__ == "__main__":
    download_all()