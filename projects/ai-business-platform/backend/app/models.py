"""Imports every ORM model module so Base.metadata is complete.

Alembic (autogenerate) and tests import this; add new model modules here.
"""

from app.ai.extraction import models as extraction_models  # noqa: F401
from app.ai.monitoring import models as monitoring_models  # noqa: F401
from app.ai.rag import models as rag_models  # noqa: F401
from app.modules.auth import models as auth_models  # noqa: F401
from app.modules.documents import models as documents_models  # noqa: F401
from app.modules.integration import models as integration_models  # noqa: F401
from app.modules.users import models as users_models  # noqa: F401
