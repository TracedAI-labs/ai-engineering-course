"""Estimate memory for a model's weights at inference and for training it."""

# ZeRO's count for mixed-precision Adam: 2 bytes fp16 weights + 2 bytes fp16 gradients
# + 12 bytes of fp32 optimizer state (weight copy, momentum, variance).
TRAINING_BYTES_PER_PARAM = 16


def weights_gb(params, bits):
    """Decimal GB for the weights alone (no activations, no KV cache)."""
    return params * bits / 8 / 1e9


def training_gb(params):
    """Decimal GB of model state for mixed-precision Adam training (no activations)."""
    return params * TRAINING_BYTES_PER_PARAM / 1e9


if __name__ == "__main__":
    params = 7e9
    print("7B-parameter model, weights only:")
    for bits in (32, 16, 8, 4):
        print(f"  {bits:>2}-bit: {weights_gb(params, bits):6.1f} GB")
    train = training_gb(params)
    ratio = train / weights_gb(params, 16)
    print(f"Training (mixed-precision Adam, 16 bytes/param): {train:.1f} GB")
    print(f"That is {ratio:.0f}x the 16-bit inference weights.")
