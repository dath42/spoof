import sqlalchemy as sa
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.shared_kernel.adapters.db.model_base import GUID, Base, IsArchived
from src.tariffication.adapters.db.models.reference_books import OKS, Division


class TarifficationUser(Base):
    __tablename__ = 'tariffication_users'
    __table_args__ = ({'schema': 'tariffication'},)

    email: Mapped[str] = mapped_column(sa.String(255))


class ResponsiblePerson(IsArchived, GUID, Base):
    __tablename__ = 'responsible_persons'
    __table_args__ = ({'schema': 'tariffication'},)

    full_name: Mapped[str] = mapped_column(sa.String(255))
    user_id: Mapped[int | None] = mapped_column(
        sa.BigInteger,
        sa.ForeignKey('tariffication.tariffication_users.id', ondelete='RESTRICT'),
        nullable=True,
    )
    oks_id: Mapped[int] = mapped_column(
        sa.BigInteger,
        sa.ForeignKey('tariffication.oks.id', ondelete='RESTRICT'),
    )
    division_id: Mapped[int] = mapped_column(
        sa.BigInteger,
        sa.ForeignKey('tariffication.divisions.id', ondelete='RESTRICT'),
    )
    email: Mapped[str] = mapped_column(sa.String(255), index=True)

    oks: Mapped[OKS] = relationship(backref='responsible_persons')
    division: Mapped[Division] = relationship(backref='responsible_persons')
