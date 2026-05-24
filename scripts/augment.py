import cv2
import albumentations as A

def augment_scan(image_path, output_path):
    img = cv2.imread(image_path)
    transform = A.Compose([
        A.GaussNoise(var_limit=(10.0, 50.0), p=0.5),
        A.ISONoise(intensity=(0.1, 0.5), p=0.4),
        A.MotionBlur(blur_limit=(3, 7), p=0.5),
        A.GaussianBlur(blur_limit=(3, 5), p=0.3),
        A.RandomBrightnessContrast(brightness_limit=0.2, contrast_limit=0.2, p=0.8),
        A.ColorJitter(brightness=0.1, contrast=0.1, saturation=0.1, hue=0.03, p=0.5),
        A.Perspective(scale=(0.02, 0.08), keep_size=True, p=0.4),
        A.ShiftScaleRotate(shift_limit=0.02, scale_limit=0.1, rotate_limit=3, p=0.6),
        A.OpticalDistortion(distort_limit=0.05, shift_limit=0.05, p=0.3),
        A.ImageCompression(quality_lower=40, quality_upper=90, p=0.5),
    ])
    augmented = transform(image=img)["image"]
    cv2.imwrite(output_path, augmented)
