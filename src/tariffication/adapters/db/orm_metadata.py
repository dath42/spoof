from __future__ import annotations

from src.shared_kernel.adapters.db.model_base import Base
from src.shared_kernel.adapters.db.model_loader import import_submodules


import_submodules('src.tariffication.adapters.db.models')

metadata = Base.metadata
