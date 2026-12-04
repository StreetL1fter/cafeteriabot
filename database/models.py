from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Integer, String, create_engine, func, select
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, sessionmaker

DATABASE_URL = "sqlite:///monti.db"
engine = create_engine(DATABASE_URL, echo=False)
SessionLocal = sessionmaker(bind=engine, expire_on_commit=False)


class Base(DeclarativeBase):
    def __repr__(self) -> str:
        columns = ", ".join(
            f"{col.name}={getattr(self, col.name)!r}"
            for col in self.__table__.columns
        )
        return f"<{self.__class__.__name__}({columns})>"


class User(Base):
    __tablename__ = "users"

    user_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str | None] = mapped_column(String(255), nullable=True)
    phone: Mapped[str | None] = mapped_column(String(50), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now()
    )


class Product(Base):
    __tablename__ = "products"

    product_key: Mapped[str] = mapped_column(String(100), primary_key=True)
    name: Mapped[str | None] = mapped_column(String(255), nullable=True)
    size: Mapped[str | None] = mapped_column(String(50), nullable=True)
    price: Mapped[int | None] = mapped_column(Integer, nullable=True)
    is_available: Mapped[int] = mapped_column(Integer, default=1)


class Order(Base):
    __tablename__ = "orders"

    order_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.user_id"))
    items: Mapped[str | None] = mapped_column(String, nullable=True)
    total_price: Mapped[int | None] = mapped_column(Integer, nullable=True)
    status: Mapped[str] = mapped_column(String(50), default="new")
    created_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now()
    )


def init_db() -> None:
    Base.metadata.create_all(bind=engine)


def save_user(user_id: int, name: str, phone:str)-> None:
    with SessionLocal() as session:
        user = session.get(User,user_id)
        if user is None:
            user = User(user_id=user_id,name=name,phone=phone)
            session.add(user)
        else:
            user.name = name
            user.phone = phone
    session.commit()


def save_order(user_id: int, items_json: str, total_price: int) -> int:
    with SessionLocal() as session:
        order = Order(
            user_id=user_id,
            items=items_json,
            total_price=total_price,
        )
        session.add(order)
        session.commit()
        session.refresh(order)
        return order.order_id


def get_recent_orders(limit: int = 5) -> list[Order]:
    with SessionLocal() as session:
        stmt = select(Order).order_by(Order.order_id.desc()).limit(limit)
        return list(session.scalars(stmt).all())


def get_all_users() -> list[int]:
    with SessionLocal() as session:
        stmt = select(User.user_id).distinct()
        return list(session.scalars(stmt).all())


def get_all_sum() -> int:
    with SessionLocal() as session:
        stmt = select(func.coalesce(func.sum(Order.total_price), 0))
        return int(session.scalar(stmt) or 0)


def get_all_count() -> int:
    with SessionLocal() as session:
        stmt = select(func.count(Order.order_id))
        return int(session.scalar(stmt) or 0)


def get_user_by_order_id(order_id: int) -> int:
    with SessionLocal() as session:
        order = session.get(Order, order_id)
        return order.user_id if order else 0

def make_order_done(order_id:int) -> bool:
    with SessionLocal() as session:
        order = session.get(Order,order_id)
        if order is None:
            return False
        order.status = "None"
        session.commit()
        return True