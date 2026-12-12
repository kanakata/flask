import math
from typing import Any, Callable, Dict, Optional

from sqlalchemy import (
    Column,
    Integer,
    MetaData,
    Numeric,
    String,
    Table,
    and_,
    create_engine,
    func,
    select,
)
from sqlalchemy.engine import Engine

# Swap between SQLite and MySQL:
# engine = create_engine("sqlite:////database/nyathi.sqlite")
# engine = create_engine("mysql+pymysql://user:password@localhost:3306/shop_db")

metadata = MetaData()

products_table = Table(
    "products",
    metadata,
    Column("id", Integer, primary_key=True),
    Column("name", String(150), nullable=False),
    Column("product_category", String(100), nullable=False, index=True),
    Column("price", Numeric(10, 2), nullable=False, index=True),
)


class ProductsRepository:
    """Query builder layer corresponding to ProductsModel + DB::table('products')."""

    @staticmethod
    def __init__(self) -> None:
        self.engine = create_engine("sqlite:////database/nyathi.sqlite")

    @staticmethod
    def normalize_category(category: str) -> str:
        return category.replace("+", " ").strip()

    def _run_paginated_query(
        self, condition: Optional[Any], per_page: int, offset: int
    ) -> Dict[str, Any]:
        with self.engine.connect() as conn:
            count_stmt = select(func.count()).select_from(products_table)
            data_stmt = select(products_table)

            if condition is not None:
                count_stmt = count_stmt.where(condition)
                data_stmt = data_stmt.where(condition)

            total = conn.execute(count_stmt).scalar_one()
            rows = (
                conn.execute(
                    data_stmt.order_by(products_table.c.id.asc())
                    .limit(per_page)
                    .offset(offset)
                )
                .mappings()
                .all()
            )

        return {
            "data": [dict(row) for row in rows],
            "count": total,
        }

    def fetch_products(self, per_page: int, offset: int) -> Dict[str, Any]:
        return self._run_paginated_query(condition=None, per_page=per_page, offset=offset)

    def fetch_categorized_products(
        self, category: str, per_page: int, offset: int
    ) -> Dict[str, Any]:
        clean_category = self.normalize_category(category)
        condition = products_table.c.product_category == clean_category
        return self._run_paginated_query(
            condition=condition, per_page=per_page, offset=offset
        )

    def fetch_product_filtered_by_price(
        self, price: int, per_page: int, offset: int
    ) -> Dict[str, Any]:
        condition = products_table.c.price <= price
        return self._run_paginated_query(
            condition=condition, per_page=per_page, offset=offset
        )

    def fetch_products_filtered_by_category_and_price(
        self, category: str, price: int, per_page: int, offset: int
    ) -> Dict[str, Any]:
        clean_category = self.normalize_category(category)
        condition = and_(
            products_table.c.product_category == clean_category,
            products_table.c.price <= price,
        )
        return self._run_paginated_query(
            condition=condition, per_page=per_page, offset=offset
        )

    def categories_count_map(self) -> Dict[str, int]:
        """Single GROUP BY query replacing the N+1 category count loop."""
        stmt = (
            select(
                products_table.c.product_category,
                func.count(products_table.c.id).label("total"),
            )
            .group_by(products_table.c.product_category)
            .order_by(products_table.c.product_category.asc())
        )
        with self.engine.connect() as conn:
            return {
                row.product_category: row.total
                for row in conn.execute(stmt).all()
            }


class ShopController:
    """Python equivalent of App\\Http\\Controllers\\User\\ShopController."""

    def __init__(self, repo: ProductsRepository, per_page: int = 9) -> None:
        self.repo = repo
        self.per_page = per_page

    @staticmethod
    def _safe_page(page: Optional[int]) -> int:
        return max(1, int(page or 1))

    def _offset(self, page: int) -> int:
        return (page - 1) * self.per_page

    def _build_payload(
        self,
        callback: Callable[[int], Dict[str, Any]],
        page: int = 1,
        category: str = "",
        include_category: bool = False,
    ) -> Dict[str, Any]:
        current_page = self._safe_page(page)
        data = callback(current_page)
        products = data["data"]
        total = data["count"]

        cumulative_raw = current_page * self.per_page
        product_cumulative = min(cumulative_raw, total)
        total_pages = math.ceil(total / self.per_page) if total > 0 else 0

        payload: Dict[str, Any] = {
            "products": products,
            "total": total,
            "current_page": current_page,
            "per_page": self.per_page,
            "total_pages": total_pages,
            "product_cumulative": product_cumulative,
            "categories": self.repo.categories_count_map(),
        }
        if include_category:
            payload["category"] = category
        return payload

    def avail_products(
        self,
        callback: Callable[[int], Dict[str, Any]],
        page: int = 1,
        category: str = "",
        paginate: bool = False,
        price: int = 0,
    ) -> Dict[str, Any]:
        _ = price  # Kept for signature parity with PHP method
        return self._build_payload(
            callback=callback,
            page=page,
            category=category,
            include_category=bool(paginate),
        )

    def serve_categories_count(self) -> Dict[str, int]:
        return self.repo.categories_count_map()

    def serve_products_filtered_by_category(
        self, category: str, page: int = 1
    ) -> Dict[str, Any]:
        return self.avail_products(
            lambda p: self.repo.fetch_categorized_products(
                category=category,
                per_page=self.per_page,
                offset=self._offset(p),
            ),
            page=page,
            category=category,
        )

    def serve_products_filtered_by_category_and_price(
        self, category: str, price: int, page: int = 1
    ) -> Dict[str, Any]:
        return self.avail_products(
            lambda p: self.repo.fetch_products_filtered_by_category_and_price(
                category=category,
                price=price,
                per_page=self.per_page,
                offset=self._offset(p),
            ),
            page=page,
            category=category,
            price=price,
        )

    def serve_products_filtered_by_price(
        self, price: int, page: int = 1
    ) -> Dict[str, Any]:
        return self.avail_products(
            lambda p: self.repo.fetch_product_filtered_by_price(
                price=price,
                per_page=self.per_page,
                offset=self._offset(p),
            ),
            page=page,
            price=price,
        )

    def serve_requested_categorized_batch_of_products(
        self, category: str, page: int = 1
    ) -> Dict[str, Any]:
        return self.avail_products(
            lambda p: self.repo.fetch_categorized_products(
                category=category,
                per_page=self.per_page,
                offset=self._offset(p),
            ),
            page=page,
            category=category,
        )

    def serve_requested_batch_of_products(self, page: int = 1) -> Dict[str, Any]:
        return self.avail_products(
            lambda p: self.repo.fetch_products(
                per_page=self.per_page,
                offset=self._offset(p),
            ),
            page=page,
            paginate=True,
        )

    def serve_products(self, page: int = 1) -> Dict[str, Any]:
        payload = self._build_payload(
            callback=lambda p: self.repo.fetch_products(
                per_page=self.per_page,
                offset=self._offset(p),
            ),
            page=page,
            include_category=False,
        )
        return {"template": "user/pages/shop.html", "context": payload}

    def serve_categorized_products(
        self, category: str, page: int = 1
    ) -> Dict[str, Any]:
        payload = self._build_payload(
            callback=lambda p: self.repo.fetch_categorized_products(
                category=category,
                per_page=self.per_page,
                offset=self._offset(p),
            ),
            page=page,
            category=category,
            include_category=True,
        )
        return {"template": "user/pages/shop.html", "context": payload}
    
    
# if __name__ == "__main__":
#     test_engine = create_engine("sqlite:///:memory:")
#     metadata.create_all(test_engine)

#     with test_engine.begin() as conn:
#         conn.execute(
#             products_table.insert(),
#             [
#                 {"name": "Desk Lamp", "product_category": "Home Office", "price": 45},
#                 {"name": "Ergonomic Chair", "product_category": "Home Office", "price": 220},
#                 {"name": "USB-C Hub", "product_category": "Electronics", "price": 35},
#             ],
#         )

#     repo = ProductsRepository(test_engine)
#     controller = ShopController(repo=repo, per_page=9)

#     result = controller.serve_products_filtered_by_category("Home+Office", page=1)
#     print(result["total"], result["categories"])