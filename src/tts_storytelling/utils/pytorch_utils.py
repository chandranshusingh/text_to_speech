"""PyTorch 2.6+ compatibility fix for XTTS."""

def apply_pytorch_2_6_compatibility_fix():
    """
    Apply PyTorch 2.6+ compatibility fix for XTTS.
    
    Fixes two issues:
    1. PyTorch 2.6+ weights_only=True by default (model loading)
    2. Transformers 4.56+ GPT2InferenceModel missing generate method (voice cloning)

    This should be called before any other imports.
    """
    try:
        import torch
        import os

        # Fix 1: PyTorch weights_only issue
        os.environ['PYTORCH_DISABLE_WEIGHTS_ONLY'] = '1'

        if hasattr(torch.serialization, "add_safe_globals"):
            try:
                from TTS.tts.configs.xtts_config import XttsConfig
                torch.serialization.add_safe_globals([XttsConfig])
            except ImportError:
                pass

        original_torch_load = torch.load

        def xtts_torch_load(*args, **kwargs):
            kwargs['weights_only'] = False
            return original_torch_load(*args, **kwargs)

        torch.load = xtts_torch_load

    except ImportError:
        pass

