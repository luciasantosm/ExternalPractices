import cv2
import matplotlib.pyplot as plt
from tiatoolbox.tools import stainnorm


def load_image(ruta):
    return cv2.cvtColor(cv2.imread(ruta), cv2.COLOR_BGR2RGB) # Convert the image from BGR to RGB format

# 1. Update the target image and the image to be normalized

target_image = load_image("target_image_path") #Replace "target_image_path" with the actual path to your target image
original_image = load_image("original_image_path") #Replace "original_image_path" with the actual path to your original image

# 2. Compare the results of different stain normalization methods
  
method_name_list = ["Reinhard", "Ruifrok", "Macenko", "Vahadane"]

plt.figure(figsize=(15, 9))
plt.subplot(2, 3, 1)
plt.imshow(original_image)
plt.title("Source Image")
plt.axis("off")
plt.subplot(2, 3, 4)
plt.imshow(target_image)
plt.title("Target Image")
plt.axis("off")

pos = [2, 3, 5, 6]
for idx, method_name in enumerate(method_name_list):
    stain_normalizer = stainnorm.get_normalizer(method_name)
    stain_normalizer.fit(target_image)

    normed_sample = stain_normalizer.transform(original_image.copy())
    plt.subplot(2, 3, pos[idx])
    plt.imshow(normed_sample)
    plt.title(method_name.capitalize())
    plt.axis("off")

plt.tight_layout()
plt.savefig("comparacion_metodos.png", dpi=150)
plt.show()


# 3. Adjust the color normalization using the Reinhard method

norm = stainnorm.get_normalizer("Reinhard") # Change the method name you want to use for normalization (e.g., "Ruifrok", "Macenko", "Vahadane")
norm.fit(target_image)
image_norm = norm.transform(original_image)

# 4. Save the normalized image

cv2.imwrite("normalized_image_path/image_norm.tif", cv2.cvtColor(image_norm, cv2.COLOR_RGB2BGR)) #Replace "normalized_image_path" with the actual path where you want to save the normalized image