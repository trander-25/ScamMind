"""Optional independent architecture factories; tensors/dependencies supplied only on explicit use.

Not imported by package/demo. No pretrained weight download. GPU validation remains pending.
"""

from importlib import import_module
from pathlib import Path
from typing import Any

from .training import ModelPlan


def build_neural(
    plan: ModelPlan,
    *,
    vocabulary_size: int | None = None,
    feature_dimension: int | None = None,
    checkpoint: Path | None = None,
) -> Any:
    """Build the declared classifier; learned/precomputed input preparation belongs to caller.

    Return is a torch.nn.Module (optional runtime boundary). Forward signatures:
    tfidf: features[B,D]; tokens: ids[B,L],mask[B,L]; hierarchical: embeddings[B,R,D],mask[B,R].
    Pretrained: standard HuggingFace token arguments; local checkpoint only.
    """
    torch = import_module("torch")
    nn = torch.nn
    params = plan.parameters
    if plan.method in {"bert", "roberta"}:
        if checkpoint is None or not checkpoint.is_dir():
            raise ValueError("pretrained adapter requires an existing local checkpoint")
        return import_module("transformers").AutoModelForSequenceClassification.from_pretrained(
            str(checkpoint), num_labels=2, local_files_only=True
        )

    def integer(key: str) -> int:
        value = params[key]
        if not isinstance(value, int) or isinstance(value, bool) or value < 1:
            raise ValueError("positive integer architecture parameter required")
        return value

    value = params["dropout"]
    if not isinstance(value, (int, float)) or not 0 <= value < 1:
        raise ValueError("valid dropout required")
    dropout = float(value)

    def head(input_size: int) -> Any:
        hidden = params["hidden_sizes"]
        if not isinstance(hidden, list):
            raise ValueError("hidden_sizes must be integer dimensions")
        layers = []
        for dim in hidden:
            if not isinstance(dim, int) or isinstance(dim, bool) or dim < 1:
                raise ValueError("positive hidden dimension required")
            layers += [nn.Linear(input_size, dim), nn.ReLU(), nn.Dropout(dropout)]
            input_size = dim
        return nn.Sequential(*layers, nn.Linear(input_size, 1))

    if plan.method == "mlp_tfidf":
        if feature_dimension is None or feature_dimension < 1:
            raise ValueError("fitted TF-IDF dimension required")
        return nn.Sequential(head(feature_dimension), nn.Sigmoid(), nn.Flatten(start_dim=0))
    if plan.method not in {"mlp_embed", "bilstm", "transformer", "hierarchical"}:
        raise ValueError("method is not a neural architecture")

    # Dynamic optional subclass avoids importing torch into the lightweight package path.
    module_base: Any = nn.Module

    class Encoder(module_base):  # type: ignore[misc]
        def __init__(self) -> None:
            super().__init__()
            self.kind = plan.method
            if self.kind == "hierarchical":
                dim = integer("embedding_dim")
            else:
                if vocabulary_size is None or vocabulary_size < 2:
                    raise ValueError("training-fitted vocabulary required")
                dim = integer("embedding_dim")
                self.embedding = nn.Embedding(vocabulary_size, dim, padding_idx=0)
            if self.kind == "mlp_embed":
                self.classifier = head(dim)
            elif self.kind == "bilstm":
                hidden = integer("hidden_dim")
                self.sequence = nn.LSTM(
                    dim,
                    hidden,
                    integer("layers"),
                    bidirectional=True,
                    batch_first=True,
                    dropout=dropout,
                )
                self.classifier = nn.Sequential(nn.Dropout(dropout), nn.Linear(hidden * 2, 1))
            else:
                layer = nn.TransformerEncoderLayer(
                    d_model=dim,
                    nhead=integer("heads"),
                    dim_feedforward=integer("feedforward_dim"),
                    dropout=dropout,
                    batch_first=True,
                    norm_first=True,
                )
                self.sequence = nn.TransformerEncoder(layer, integer("layers"))
                if self.kind == "transformer":
                    self.position = nn.Embedding(integer("max_length"), dim)
                self.classifier = nn.Linear(dim, 1)

        def forward(self, inputs: Any, mask: Any) -> Any:
            x = inputs if self.kind == "hierarchical" else self.embedding(inputs)
            if self.kind == "bilstm":
                # Source profile uses padded final hidden states, not packed sequences.
                _, (hidden, _) = self.sequence(x)
                pooled = torch.cat([hidden[-2], hidden[-1]], dim=-1)
            else:
                if self.kind == "transformer":
                    x = x + self.position(torch.arange(x.shape[1], device=x.device))[None, :, :]
                if self.kind in {"transformer", "hierarchical"}:
                    x = self.sequence(x, src_key_padding_mask=mask == 0)
                weights = mask.unsqueeze(-1).float()
                pooled = (x * weights).sum(1) / weights.sum(1).clamp(min=1)
            return torch.sigmoid(self.classifier(pooled)).squeeze(-1)

    return Encoder()


def train_tensor_classifier(
    model: Any,
    batches: Any,
    *,
    epochs: int,
    learning_rate: float,
    weight_decay: float,
    clip_norm: float,
    warmup_fraction: float,
) -> Any:
    """Future scaffold for prepared binary tensors; no model/data loading or saving."""
    torch = import_module("torch")
    if epochs < 1 or len(batches) < 1 or not 0 <= warmup_fraction <= 1:
        raise ValueError("nonempty prepared training batches and positive epochs required")
    optimizer = torch.optim.AdamW(model.parameters(), lr=learning_rate, weight_decay=weight_decay)
    steps = epochs * len(batches)
    scheduler = import_module("transformers").get_cosine_schedule_with_warmup(
        optimizer, num_warmup_steps=max(1, int(steps * warmup_fraction)), num_training_steps=steps
    )
    best_loss, best_state = float("inf"), None
    for _ in range(epochs):
        model.train()
        total = 0.0
        for inputs, mask, labels in batches:
            optimizer.zero_grad()
            output = model(inputs) if mask is None else model(inputs, mask)
            loss = torch.nn.functional.binary_cross_entropy(
                output.reshape(-1), labels.float().reshape(-1)
            )
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), clip_norm)
            optimizer.step()
            scheduler.step()
            total += float(loss.detach().item())
        if total < best_loss:
            best_loss = total
            best_state = {
                key: value.detach().cpu().clone() for key, value in model.state_dict().items()
            }
    if best_state is not None:
        model.load_state_dict(best_state)
    return model
