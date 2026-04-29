"""
Data Loading and Augmentation for Brain Tumor Segmentation
Supports BraTS NIfTI format and standard image formats
"""

import numpy as np
import tensorflow as tf
from tensorflow.keras import layers
import nibabel as nib
from pathlib import Path
import cv2


class BraTSDataset:
    """
    Dataset loader for BraTS NIfTI format
    Handles multi-modal MRI (T1, T1ce, T2, FLAIR)
    """
    
    def __init__(self, data_dir, img_size=128, modalities=['t1c'], use_middle_slice=True):
        """
        Initialize BraTS dataset
        
        Args:
            data_dir: Path to BraTS data directory
            img_size: Target image size
            modalities: List of modalities to use ['t1', 't1c', 't2', 'flair']
            use_middle_slice: If True, use middle slice; if False, use 3D volumes
        """
        self.data_dir = Path(data_dir)
        self.img_size = img_size
        self.modalities = modalities
        self.use_middle_slice = use_middle_slice
        
        # Find all cases
        self.cases = self._find_cases()
        print(f"Found {len(self.cases)} BraTS cases")
    
    def _find_cases(self):
        """Find all BraTS cases with segmentation masks"""
        # Look for segmentation files
        seg_files = list(self.data_dir.glob("**/*-seg.nii.gz"))
        cases = []
        
        for seg_file in seg_files:
            case_dir = seg_file.parent
            # Check if required modalities exist
            has_modalities = True
            for mod in self.modalities:
                mod_files = list(case_dir.glob(f"*-{mod}.nii.gz"))
                if not mod_files:
                    # Try alternative naming
                    alt_names = {'t1c': 't1gd', 'flair': 't2f'}
                    alt = alt_names.get(mod, mod)
                    mod_files = list(case_dir.glob(f"*-{alt}.nii.gz"))
                if not mod_files:
                    has_modalities = False
                    break
            
            if has_modalities:
                cases.append(case_dir)
        
        return cases
    
    def load_case(self, case_idx):
        """
        Load a single case with all modalities
        
        Args:
            case_idx: Index of case to load
        
        Returns:
            Tuple of (image, mask) where image shape depends on modalities
        """
        case_dir = self.cases[case_idx]
        
        # Load segmentation mask
        seg_file = list(case_dir.glob("*-seg.nii.gz"))[0]
        seg_vol = nib.load(str(seg_file)).get_fdata()
        
        # Load modalities
        images = []
        for mod in self.modalities:
            mod_files = list(case_dir.glob(f"*-{mod}.nii.gz"))
            if not mod_files:
                alt_names = {'t1c': 't1gd', 'flair': 't2f'}
                alt = alt_names.get(mod, mod)
                mod_files = list(case_dir.glob(f"*-{alt}.nii.gz"))
            
            if mod_files:
                vol = nib.load(str(mod_files[0])).get_fdata()
                images.append(vol)
        
        # Process based on 2D or 3D
        if self.use_middle_slice:
            # Use middle slice
            z = seg_vol.shape[2] // 2
            
            # Process segmentation
            seg_slice = seg_vol[:, :, z]
            seg_binary = (seg_slice > 0).astype(np.float32)
            
            # Process images
            img_slices = []
            for img in images:
                img_slice = img[:, :, z]
                img_norm = self._normalize_slice(img_slice)
                img_resized = cv2.resize(img_norm, (self.img_size, self.img_size))
                img_slices.append(img_resized)
            
            # Stack modalities
            if len(img_slices) == 1:
                image = img_slices[0][..., np.newaxis]
            else:
                image = np.stack(img_slices, axis=-1)
            
            # Resize mask
            mask_resized = cv2.resize(seg_binary, (self.img_size, self.img_size))
            mask = mask_resized[..., np.newaxis]
        else:
            # Use full 3D volume (for 3D U-Net)
            raise NotImplementedError("3D volume processing not yet implemented")
        
        return image, mask
    
    def _normalize_slice(self, slice_data):
        """Normalize slice to [0, 1]"""
        slice_data = slice_data.astype(np.float32)
        min_val = np.percentile(slice_data, 1)
        max_val = np.percentile(slice_data, 99)
        slice_data = np.clip(slice_data, min_val, max_val)
        slice_data = (slice_data - min_val) / (max_val - min_val + 1e-8)
        return slice_data
    
    def __len__(self):
        return len(self.cases)
    
    def __getitem__(self, idx):
        return self.load_case(idx)


def create_augmentation_layer():
    """
    Create a data augmentation pipeline using TensorFlow layers
    
    Returns:
        Sequential model with augmentation layers
    """
    augmentation = tf.keras.Sequential([
        # Random rotation (±15 degrees)
        layers.RandomRotation(0.0833, fill_mode='constant'),  # 15/180 ≈ 0.0833
        
        # Random horizontal and vertical flip
        layers.RandomFlip("horizontal_and_vertical"),
        
        # Random zoom (0.9-1.1x)
        layers.RandomZoom(0.1, fill_mode='constant'),
        
        # Random contrast
        layers.RandomContrast(0.1),
        
        # Random brightness
        layers.RandomBrightness(0.1),
    ], name="augmentation")
    
    return augmentation


def elastic_transform(image, mask, alpha=1, sigma=50, random_state=None):
    """
    Apply elastic deformation to image and mask
    
    Args:
        image: Input image
        mask: Input mask
        alpha: Scale of transformation
        sigma: Smoothness of transformation
        random_state: Random seed
    
    Returns:
        Transformed image and mask
    """
    if random_state is None:
        random_state = np.random.RandomState(None)
    
    shape = image.shape[:2]
    
    # Generate random displacement fields
    dx = random_state.rand(*shape) * 2 - 1
    dy = random_state.rand(*shape) * 2 - 1
    
    # Smooth displacement fields
    dx = cv2.GaussianBlur(dx, (0, 0), sigmaX=sigma, sigmaY=sigma)
    dy = cv2.GaussianBlur(dy, (0, 0), sigmaX=sigma, sigmaY=sigma)
    
    # Scale
    dx *= alpha
    dy *= alpha
    
    # Create grid
    x, y = np.meshgrid(np.arange(shape[1]), np.arange(shape[0]))
    
    # Apply displacement
    x_new = x + dx
    y_new = y + dy
    
    # Ensure coordinates are within bounds
    x_new = np.clip(x_new, 0, shape[1] - 1)
    y_new = np.clip(y_new, 0, shape[0] - 1)
    
    # Interpolate
    image_transformed = cv2.remap(image, x_new.astype(np.float32), y_new.astype(np.float32),
                                   cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
    mask_transformed = cv2.remap(mask, x_new.astype(np.float32), y_new.astype(np.float32),
                                  cv2.INTER_NEAREST, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
    
    return image_transformed, mask_transformed


def create_tf_dataset(images, masks, batch_size=8, shuffle=True, augment=True, augment_prob=0.5):
    """
    Create a TensorFlow dataset from numpy arrays
    
    Args:
        images: Array of images
        masks: Array of masks
        batch_size: Batch size
        shuffle: Whether to shuffle the dataset
        augment: Whether to apply augmentation
        augment_prob: Probability of applying augmentation
    
    Returns:
        tf.data.Dataset
    """
    # Create dataset from slices
    dataset = tf.data.Dataset.from_tensor_slices((images, masks))
    
    # Shuffle
    if shuffle:
        dataset = dataset.shuffle(buffer_size=min(1000, len(images)))
    
    # Augmentation function
    if augment:
        augmentation_layer = create_augmentation_layer()
        
        def augment_fn(image, mask):
            # Randomly apply augmentation
            should_augment = tf.random.uniform([]) < augment_prob
            
            if should_augment:
                # Apply same augmentation to both image and mask
                image_aug = augmentation_layer(image, training=True)
                mask_aug = augmentation_layer(mask, training=True)
                return image_aug, mask_aug
            else:
                return image, mask
        
        dataset = dataset.map(augment_fn, num_parallel_calls=tf.data.AUTOTUNE)
    
    # Batch and prefetch
    dataset = dataset.batch(batch_size)
    dataset = dataset.prefetch(tf.data.AUTOTUNE)
    
    return dataset


def load_image_dataset(data_dir, img_size=128, validation_split=0.2, test_split=0.0, seed=42):
    """
    Load image dataset from directory structure (Kaggle format)
    
    Expected structure:
    data_dir/
        class1/
            img1.png
            img2.png
        class2/
            img3.png
            ...
    
    Args:
        data_dir: Path to data directory
        img_size: Target image size
        validation_split: Fraction for validation
        test_split: Fraction for test
        seed: Random seed
    
    Returns:
        train_ds, val_ds, test_ds
    """
    data_dir = Path(data_dir)
    
    # Load all images
    image_paths = []
    labels = []
    
    for class_dir in sorted(data_dir.iterdir()):
        if class_dir.is_dir():
            class_name = class_dir.name
            class_idx = sorted([d.name for d in data_dir.iterdir() if d.is_dir()]).index(class_name)
            
            for img_path in class_dir.glob("*"):
                if img_path.suffix.lower() in ['.png', '.jpg', '.jpeg', '.bmp', '.tiff']:
                    image_paths.append(str(img_path))
                    labels.append(class_idx)
    
    # Convert to arrays
    image_paths = np.array(image_paths)
    labels = np.array(labels)
    
    # Shuffle
    rng = np.random.default_rng(seed)
    indices = rng.permutation(len(image_paths))
    image_paths = image_paths[indices]
    labels = labels[indices]
    
    # Split
    n_total = len(image_paths)
    n_val = int(n_total * validation_split)
    n_test = int(n_total * test_split)
    n_train = n_total - n_val - n_test
    
    train_paths = image_paths[:n_train]
    train_labels = labels[:n_train]
    val_paths = image_paths[n_train:n_train+n_val]
    val_labels = labels[n_train:n_train+n_val]
    test_paths = image_paths[n_train+n_val:]
    test_labels = labels[n_train+n_val:]
    
    # Load and preprocess images
    def load_images(paths, labels, size):
        images = []
        for path in paths:
            img = cv2.imread(path, cv2.IMREAD_GRAYSCALE)
            img = cv2.resize(img, (size, size))
            img = img.astype(np.float32) / 255.0
            images.append(img[..., np.newaxis])
        return np.array(images), np.array(labels)
    
    train_images, train_labels = load_images(train_paths, train_labels, img_size)
    val_images, val_labels = load_images(val_paths, val_labels, img_size)
    test_images, test_labels = load_images(test_paths, test_labels, img_size)
    
    return (train_images, train_labels), (val_images, val_labels), (test_images, test_labels)


def balanced_batch_sampler(images, masks, batch_size=8):
    """
    Create batches with balanced tumor/non-tumor samples
    Helps with class imbalance
    
    Args:
        images: Array of images
        masks: Array of masks
        batch_size: Batch size
    
    Returns:
        Generator yielding (batch_images, batch_masks)
    """
    # Separate tumor and non-tumor samples
    has_tumor = np.sum(masks, axis=(1, 2, 3)) > 0
    tumor_indices = np.where(has_tumor)[0]
    no_tumor_indices = np.where(~has_tumor)[0]
    
    while True:
        batch_images = []
        batch_masks = []
        
        # Sample half from each class
        n_tumor = batch_size // 2
        n_no_tumor = batch_size - n_tumor
        
        if len(tumor_indices) > 0:
            tumor_sample = np.random.choice(tumor_indices, size=min(n_tumor, len(tumor_indices)), replace=True)
            for idx in tumor_sample:
                batch_images.append(images[idx])
                batch_masks.append(masks[idx])
        
        if len(no_tumor_indices) > 0:
            no_tumor_sample = np.random.choice(no_tumor_indices, size=min(n_no_tumor, len(no_tumor_indices)), replace=True)
            for idx in no_tumor_sample:
                batch_images.append(images[idx])
                batch_masks.append(masks[idx])
        
        # If not enough samples, pad with random
        while len(batch_images) < batch_size:
            random_idx = np.random.randint(len(images))
            batch_images.append(images[random_idx])
            batch_masks.append(masks[random_idx])
        
        yield np.array(batch_images), np.array(batch_masks)


class WeightedLossSampler:
    """
    Sample with weights inversely proportional to tumor area
    Gives more weight to samples with small tumors (hard examples)
    """
    
    def __init__(self, masks, beta=0.9):
        """
        Args:
            masks: Array of masks
            beta: Weighting exponent (higher = more emphasis on small tumors)
        """
        # Calculate tumor area for each sample
        tumor_areas = np.sum(masks, axis=(1, 2, 3))
        
        # Inverse weighting (smaller area = higher weight)
        weights = 1.0 / (tumor_areas + 1e-8)
        weights = weights ** beta
        
        # Normalize
        self.weights = weights / np.sum(weights)
    
    def sample(self, batch_size):
        """Sample indices with replacement using weights"""
        indices = np.random.choice(len(self.weights), size=batch_size, p=self.weights, replace=True)
        return indices
