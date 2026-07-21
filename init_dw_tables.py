import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import asyncio
from sqlalchemy import text
from sqlalchemy.ext.asyncio import create_async_engine, AsyncEngine, AsyncSession

from app.conf.app_config import app_config


class DWTableInitializer:
    def __init__(self):
        self.config = app_config.db_dw
        self.engine: AsyncEngine | None = None

    def _get_url(self) -> str:
        return (
            f"mysql+asyncmy://{self.config.user}:{self.config.password}"
            f"@{self.config.host}:{self.config.port}/{self.config.database}"
            f"?charset=utf8mb4"
        )

    def init_engine(self):
        self.engine = create_async_engine(
            url=self._get_url(),
            echo=False,
            connect_args={"ssl": False}
        )

    async def create_tables(self):
        async with AsyncSession(self.engine) as session:
            await session.execute(text("SET time_zone = '+08:00'"))

            await session.execute(text("DROP TABLE IF EXISTS fact_order"))
            await session.execute(text("DROP TABLE IF EXISTS dim_customer"))
            await session.execute(text("DROP TABLE IF EXISTS dim_date"))
            await session.execute(text("DROP TABLE IF EXISTS dim_product"))
            await session.execute(text("DROP TABLE IF EXISTS dim_region"))

            await session.execute(text("""
                CREATE TABLE IF NOT EXISTS dim_customer (
                    customer_id INT PRIMARY KEY AUTO_INCREMENT,
                    customer_name VARCHAR(100) NOT NULL,
                    customer_type VARCHAR(20) NOT NULL COMMENT '个人/企业',
                    phone VARCHAR(20),
                    email VARCHAR(100),
                    registration_date DATE NOT NULL,
                    address VARCHAR(200),
                    level VARCHAR(20) DEFAULT '普通' COMMENT '普通/银卡/金卡/钻石'
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='客户维度表'
            """))

            await session.execute(text("""
                CREATE TABLE IF NOT EXISTS dim_date (
                    date_id INT PRIMARY KEY COMMENT 'YYYYMMDD格式',
                    full_date DATE NOT NULL,
                    year INT NOT NULL,
                    quarter INT NOT NULL,
                    month INT NOT NULL,
                    day INT NOT NULL,
                    day_of_week INT NOT NULL COMMENT '1-周一, 7-周日',
                    week_of_year INT NOT NULL,
                    is_weekend TINYINT(1) DEFAULT 0 COMMENT '0-工作日, 1-周末',
                    is_holiday TINYINT(1) DEFAULT 0 COMMENT '0-非节假日, 1-节假日',
                    month_name VARCHAR(20),
                    season VARCHAR(10) COMMENT '春/夏/秋/冬'
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='日期维度表'
            """))

            await session.execute(text("""
                CREATE TABLE IF NOT EXISTS dim_product (
                    product_id INT PRIMARY KEY AUTO_INCREMENT,
                    product_name VARCHAR(100) NOT NULL,
                    category VARCHAR(50) NOT NULL,
                    sub_category VARCHAR(50),
                    brand VARCHAR(50),
                    price DECIMAL(10,2) NOT NULL,
                    unit VARCHAR(20) DEFAULT '件',
                    status VARCHAR(20) DEFAULT '在售' COMMENT '在售/下架/库存不足'
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='产品维度表'
            """))

            await session.execute(text("""
                CREATE TABLE IF NOT EXISTS dim_region (
                    region_id INT PRIMARY KEY AUTO_INCREMENT,
                    region_name VARCHAR(100) NOT NULL,
                    province VARCHAR(50) NOT NULL,
                    city VARCHAR(50) NOT NULL,
                    district VARCHAR(50),
                    region_level VARCHAR(20) COMMENT '省/市/区',
                    population INT DEFAULT 0
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='地区维度表'
            """))

            await session.execute(text("""
                CREATE TABLE IF NOT EXISTS fact_order (
                    order_id INT PRIMARY KEY AUTO_INCREMENT,
                    customer_id INT NOT NULL,
                    product_id INT NOT NULL,
                    region_id INT NOT NULL,
                    date_id INT NOT NULL,
                    quantity INT NOT NULL DEFAULT 1,
                    unit_price DECIMAL(10,2) NOT NULL,
                    amount DECIMAL(12,2) NOT NULL,
                    discount DECIMAL(5,2) DEFAULT 0,
                    actual_amount DECIMAL(12,2) NOT NULL,
                    status VARCHAR(20) DEFAULT '待付款' COMMENT '待付款/已付款/已发货/已完成/已取消',
                    payment_method VARCHAR(20),
                    FOREIGN KEY (customer_id) REFERENCES dim_customer(customer_id),
                    FOREIGN KEY (product_id) REFERENCES dim_product(product_id),
                    FOREIGN KEY (region_id) REFERENCES dim_region(region_id),
                    FOREIGN KEY (date_id) REFERENCES dim_date(date_id)
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='订单事实表'
            """))

            await session.commit()
            print("[OK] 所有表创建成功")

    async def insert_dim_customer(self):
        async with AsyncSession(self.engine) as session:
            await session.execute(text("""
                INSERT INTO dim_customer (customer_name, customer_type, phone, email, registration_date, address, level) VALUES
                ('张三', '个人', '13800138001', 'zhangsan@example.com', '2024-01-15', '北京市朝阳区建国路88号', '金卡'),
                ('李四', '个人', '13800138002', 'lisi@example.com', '2024-02-20', '上海市浦东新区陆家嘴环路1000号', '银卡'),
                ('王五', '个人', '13800138003', 'wangwu@example.com', '2024-03-10', '广州市天河区珠江新城', '普通'),
                ('赵六', '企业', '13800138004', 'zhaoliu@company.com', '2024-01-05', '深圳市南山区科技园', '钻石'),
                ('钱七', '个人', '13800138005', 'qianqi@example.com', '2024-04-08', '杭州市西湖区文三路', '金卡'),
                ('孙八', '企业', '13800138006', 'sunba@company.com', '2024-02-28', '南京市鼓楼区中山路', '银卡'),
                ('周九', '个人', '13800138007', 'zhoujiu@example.com', '2024-05-15', '成都市锦江区春熙路', '普通'),
                ('吴十', '个人', '13800138008', 'wushi@example.com', '2024-06-01', '武汉市江汉区解放大道', '金卡'),
                ('郑十一', '企业', '13800138009', 'zheng11@company.com', '2024-03-20', '西安市雁塔区高新路', '钻石'),
                ('王小明', '个人', '13800138010', 'wangxm@example.com', '2024-07-10', '重庆市渝中区解放碑', '银卡')
            """))
            await session.commit()
            print("[OK] 客户维度表数据插入成功")

    async def insert_dim_date(self):
        async with AsyncSession(self.engine) as session:
            dates = []
            import datetime
            start_date = datetime.date(2024, 1, 1)
            end_date = datetime.date(2024, 12, 31)
            
            current_date = start_date
            while current_date <= end_date:
                date_id = int(current_date.strftime("%Y%m%d"))
                year = current_date.year
                month = current_date.month
                day = current_date.day
                quarter = (month - 1) // 3 + 1
                day_of_week = current_date.isoweekday()
                week_of_year = current_date.isocalendar()[1]
                is_weekend = 1 if day_of_week in (6, 7) else 0
                
                holidays = [
                    (1, 1), (1, 2), (1, 3),
                    (2, 9), (2, 10), (2, 11), (2, 12), (2, 13), (2, 14), (2, 15),
                    (4, 4), (4, 5), (4, 6),
                    (5, 1), (5, 2), (5, 3), (5, 4), (5, 5),
                    (6, 10), (6, 11), (6, 12),
                    (9, 15), (9, 16), (9, 17),
                    (10, 1), (10, 2), (10, 3), (10, 4), (10, 5), (10, 6), (10, 7)
                ]
                is_holiday = 1 if (month, day) in holidays else 0
                
                month_name = ["一月", "二月", "三月", "四月", "五月", "六月",
                              "七月", "八月", "九月", "十月", "十一月", "十二月"][month - 1]
                
                season = "春" if month in (3, 4, 5) else \
                         "夏" if month in (6, 7, 8) else \
                         "秋" if month in (9, 10, 11) else "冬"
                
                dates.append((date_id, str(current_date), year, quarter, month, day,
                              day_of_week, week_of_year, is_weekend, is_holiday, month_name, season))
                current_date += datetime.timedelta(days=1)
            
            placeholders = ",".join(["(:date_id{}, :full_date{}, :year{}, :quarter{}, :month{}, :day{}, "
                                    ":day_of_week{}, :week_of_year{}, :is_weekend{}, :is_holiday{}, "
                                    ":month_name{}, :season{})".format(i, i, i, i, i, i, i, i, i, i, i, i) 
                                    for i in range(len(dates))])
            
            params = {}
            for i, (date_id, full_date, year, quarter, month, day, day_of_week, 
                    week_of_year, is_weekend, is_holiday, month_name, season) in enumerate(dates):
                params[f"date_id{i}"] = date_id
                params[f"full_date{i}"] = full_date
                params[f"year{i}"] = year
                params[f"quarter{i}"] = quarter
                params[f"month{i}"] = month
                params[f"day{i}"] = day
                params[f"day_of_week{i}"] = day_of_week
                params[f"week_of_year{i}"] = week_of_year
                params[f"is_weekend{i}"] = is_weekend
                params[f"is_holiday{i}"] = is_holiday
                params[f"month_name{i}"] = month_name
                params[f"season{i}"] = season
            
            await session.execute(text(f"""
                INSERT INTO dim_date (date_id, full_date, year, quarter, month, day, 
                                     day_of_week, week_of_year, is_weekend, is_holiday, 
                                     month_name, season) VALUES {placeholders}
            """), params)
            await session.commit()
            print("[OK] 日期维度表数据插入成功")

    async def insert_dim_product(self):
        async with AsyncSession(self.engine) as session:
            await session.execute(text("""
                INSERT INTO dim_product (product_name, category, sub_category, brand, price, unit, status) VALUES
                ('华为Mate 60 Pro', '手机', '智能手机', '华为', 6999.00, '部', '在售'),
                ('iPhone 15 Pro', '手机', '智能手机', '苹果', 8999.00, '部', '在售'),
                ('小米14', '手机', '智能手机', '小米', 3999.00, '部', '在售'),
                ('联想ThinkPad X1', '电脑', '笔记本', '联想', 12999.00, '台', '在售'),
                ('戴尔XPS 13', '电脑', '笔记本', '戴尔', 9999.00, '台', '在售'),
                ('MacBook Pro 14', '电脑', '笔记本', '苹果', 14999.00, '台', '在售'),
                ('格力空调', '家电', '空调', '格力', 4999.00, '台', '在售'),
                ('美的冰箱', '家电', '冰箱', '美的', 3999.00, '台', '在售'),
                ('海尔洗衣机', '家电', '洗衣机', '海尔', 2999.00, '台', '在售'),
                ('Nike运动鞋', '服饰', '鞋类', '耐克', 899.00, '双', '在售'),
                ('Adidas运动服', '服饰', '服装', '阿迪达斯', 599.00, '件', '在售'),
                ('李宁羽毛球拍', '运动', '器材', '李宁', 399.00, '支', '在售'),
                ('九阳豆浆机', '厨房', '小家电', '九阳', 499.00, '台', '在售'),
                ('苏泊尔电饭煲', '厨房', '小家电', '苏泊尔', 399.00, '台', '在售'),
                ('漫步者耳机', '数码', '音频设备', '漫步者', 299.00, '副', '在售'),
                ('罗技键盘', '数码', '外设', '罗技', 199.00, '个', '在售'),
                ('金士顿U盘', '数码', '存储', '金士顿', 99.00, '个', '在售'),
                ('三只松鼠坚果礼盒', '食品', '零食', '三只松鼠', 168.00, '盒', '在售'),
                ('蒙牛纯牛奶', '食品', '乳品', '蒙牛', 59.00, '箱', '在售'),
                ('农夫山泉矿泉水', '食品', '饮料', '农夫山泉', 24.00, '箱', '在售')
            """))
            await session.commit()
            print("[OK] 产品维度表数据插入成功")

    async def insert_dim_region(self):
        async with AsyncSession(self.engine) as session:
            await session.execute(text("""
                INSERT INTO dim_region (region_name, province, city, district, region_level, population) VALUES
                ('北京', '北京市', '北京市', '朝阳区', '市', 21540000),
                ('上海', '上海市', '上海市', '浦东新区', '市', 24280000),
                ('广州', '广东省', '广州市', '天河区', '市', 15300000),
                ('深圳', '广东省', '深圳市', '南山区', '市', 13440000),
                ('杭州', '浙江省', '杭州市', '西湖区', '市', 10360000),
                ('南京', '江苏省', '南京市', '鼓楼区', '市', 8505000),
                ('成都', '四川省', '成都市', '锦江区', '市', 16580000),
                ('武汉', '湖北省', '武汉市', '江汉区', '市', 11080000),
                ('西安', '陕西省', '西安市', '雁塔区', '市', 10200000),
                ('重庆', '重庆市', '重庆市', '渝中区', '市', 31240000),
                ('天津', '天津市', '天津市', '和平区', '市', 13870000),
                ('苏州', '江苏省', '苏州市', '姑苏区', '市', 10750000),
                ('郑州', '河南省', '郑州市', '金水区', '市', 10350000),
                ('长沙', '湖南省', '长沙市', '芙蓉区', '市', 8155000),
                ('青岛', '山东省', '青岛市', '市南区', '市', 9490000)
            """))
            await session.commit()
            print("[OK] 地区维度表数据插入成功")

    async def insert_fact_order(self):
        async with AsyncSession(self.engine) as session:
            await session.execute(text("""
                INSERT INTO fact_order (customer_id, product_id, region_id, date_id, quantity, unit_price, amount, discount, actual_amount, status, payment_method) VALUES
                (1, 1, 1, 20240115, 1, 6999.00, 6999.00, 0.10, 6299.10, '已完成', '支付宝'),
                (2, 2, 2, 20240220, 1, 8999.00, 8999.00, 0.05, 8549.05, '已完成', '微信支付'),
                (3, 3, 3, 20240310, 2, 3999.00, 7998.00, 0.15, 6798.30, '已完成', '银行卡'),
                (4, 4, 4, 20240105, 3, 12999.00, 38997.00, 0.20, 31197.60, '已发货', '企业转账'),
                (5, 5, 5, 20240408, 1, 9999.00, 9999.00, 0.08, 9199.08, '已完成', '支付宝'),
                (6, 6, 6, 20240228, 2, 14999.00, 29998.00, 0.12, 26398.24, '已付款', '银行转账'),
                (7, 7, 7, 20240515, 1, 4999.00, 4999.00, 0.00, 4999.00, '待付款', '支付宝'),
                (8, 8, 8, 20240601, 1, 3999.00, 3999.00, 0.05, 3799.05, '已完成', '微信支付'),
                (9, 9, 9, 20240320, 2, 2999.00, 5998.00, 0.10, 5398.20, '已完成', '银行卡'),
                (10, 10, 10, 20240710, 3, 899.00, 2697.00, 0.00, 2697.00, '已完成', '支付宝'),
                (1, 11, 1, 20240712, 2, 599.00, 1198.00, 0.08, 1102.16, '已完成', '微信支付'),
                (2, 12, 2, 20240713, 1, 399.00, 399.00, 0.00, 399.00, '已完成', '支付宝'),
                (3, 13, 3, 20240714, 2, 499.00, 998.00, 0.05, 948.10, '已发货', '银行卡'),
                (4, 14, 4, 20240715, 1, 399.00, 399.00, 0.00, 399.00, '待付款', '企业转账'),
                (5, 15, 5, 20240716, 1, 299.00, 299.00, 0.00, 299.00, '已完成', '支付宝'),
                (6, 16, 6, 20240717, 2, 199.00, 398.00, 0.10, 358.20, '已完成', '微信支付'),
                (7, 17, 7, 20240718, 5, 99.00, 495.00, 0.00, 495.00, '已完成', '支付宝'),
                (8, 18, 8, 20240719, 2, 168.00, 336.00, 0.05, 319.20, '已发货', '银行卡'),
                (9, 19, 9, 20240720, 3, 59.00, 177.00, 0.00, 177.00, '已完成', '支付宝'),
                (10, 20, 10, 20240721, 10, 24.00, 240.00, 0.08, 220.80, '已完成', '微信支付'),
                (1, 1, 1, 20240722, 1, 6999.00, 6999.00, 0.05, 6649.05, '已付款', '支付宝'),
                (2, 2, 2, 20240723, 1, 8999.00, 8999.00, 0.00, 8999.00, '待付款', '微信支付'),
                (3, 3, 3, 20240724, 1, 3999.00, 3999.00, 0.10, 3599.10, '已完成', '银行卡'),
                (4, 4, 4, 20240725, 1, 12999.00, 12999.00, 0.15, 10949.15, '已发货', '企业转账'),
                (5, 5, 5, 20240726, 2, 9999.00, 19998.00, 0.10, 17998.20, '已完成', '支付宝')
            """))
            await session.commit()
            print("[OK] 订单事实表数据插入成功")

    async def verify_data(self):
        async with AsyncSession(self.engine) as session:
            tables = ['dim_customer', 'dim_date', 'dim_product', 'dim_region', 'fact_order']
            for table in tables:
                result = await session.execute(text(f"SELECT COUNT(*) FROM {table}"))
                count = result.scalar_one()
                print(f"[INFO] {table}: {count} 条记录")

    async def close(self):
        if self.engine is not None:
            await self.engine.dispose()


async def main():
    initializer = DWTableInitializer()
    initializer.init_engine()
    
    print("[INFO] 开始初始化数据仓库表结构...")
    
    await initializer.create_tables()
    await initializer.insert_dim_customer()
    await initializer.insert_dim_date()
    await initializer.insert_dim_product()
    await initializer.insert_dim_region()
    await initializer.insert_fact_order()
    
    print("\n[INFO] 数据验证结果：")
    await initializer.verify_data()
    
    await initializer.close()
    print("\n[INFO] 数据仓库初始化完成！")


if __name__ == '__main__':
    asyncio.run(main())
