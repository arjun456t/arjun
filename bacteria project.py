import cv2
import numpy as np
import matplotlib.pyplot as plt
import pandas as pd
import os

# Prompt user to enter image path
image_path = input("Enter the full path to your petridish image: ").strip()

# Check if the file exists
if not os.path.exists(image_path):
    print("Error: The specified file does not exist.")
    exit()

# Load image
img = cv2.imread(image_path)
gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
blurred = cv2.GaussianBlur(gray, (9, 9), 2)

# Detect contours
_, thresh = cv2.threshold(blurred, 50, 255, cv2.THRESH_BINARY_INV)
contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

# Data storage
bacteria_data = []

for i, contour in enumerate(contours):
    area = cv2.contourArea(contour)
    if area < 100:
        continue  # Ignore small noise

    M = cv2.moments(contour)
    if M["m00"] == 0:
        continue
    cx = int(M["m10"] / M["m00"])
    cy = int(M["m01"] / M["m00"])

    x, y, w, h = cv2.boundingRect(contour)
    roi = img[y:y+h, x:x+w]
    mean_color = cv2.mean(roi)[:3]

    if mean_color[2] > 150:
        bacteria_type = "Type A (Red)"
    elif mean_color[1] > 150:
        bacteria_type = "Type B (Green)"
    else:
        bacteria_type = "Type C (Others)"

    bacteria_data.append({
        "ID": i + 1,
        "X": cx,
        "Y": cy,
        "Area": round(area, 2),
        "Type": bacteria_type,
        "Color": tuple(map(int, mean_color))
    })

    # Annotate image
    cv2.drawContours(img, [contour], -1, (0, 255, 0), 2)
    cv2.circle(img, (cx, cy), 5, (255, 0, 0), -1)
    cv2.putText(img, f"{i+1}", (cx+5, cy-5), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 0, 255), 1)

# Save data
df = pd.DataFrame(bacteria_data)
df.to_csv("bacteria_analysis.csv", index=False)
print("\nAnalysis saved to 'bacteria_analysis.csv':\n")
print(df)

# Plot chart
plt.figure(figsize=(8, 6))
df["Type"].value_counts().plot(kind="bar", color=["red", "green", "gray"])
plt.title("Bacterial Type Distribution")
plt.xlabel("Type")
plt.ylabel("Count")
plt.tight_layout()
plt.savefig("bacterial_distribution.png")
plt.show()

# Show final annotated image
cv2.imshow("Detected Bacteria", img)
cv2.waitKey(0)
cv2.destroyAllWindows()
