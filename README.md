# 社区美食分享平台

一款解决社区内家庭自制美食的分享与信任问题的后端服务，连接小区内的"厨艺达人"与寻找家常味的邻居。

## 核心功能

### 1. 社区LBS定位系统
- 用户加入所在社区，基于地理位置查找附近社区
- 仅同社区用户可见美食发布
- 支持公里范围内社区搜索

### 2. 美食发布系统
- 厨艺达人发布今日余量美食
- 支持盲盒模式发布
- 签署食品安全承诺书后才能发布
- 24小时自动过期

### 3. 盲盒交换机制
- 积分交换：使用平台积分进行交换
- 礼物交换：赠送自家特产进行置换
- 无现金交易，纯邻里互助模式

### 4. 食品安全承诺书
- 发布美食前必须签署
- 承诺使用新鲜食材、卫生制作
- 明确标注过敏信息

### 5. 邻里评价体系
- 完成交换后可评价
- 评分1-5星
- 支持图片评价

## 技术栈

- **后端框架**: Flask 3.0
- **数据库**: SQLite (开发) / PostgreSQL (生产)
- **ORM**: SQLAlchemy
- **迁移**: Flask-Migrate
- **认证**: JWT (Flask-JWT-Extended)
- **序列化**: Marshmallow
- **跨域**: Flask-CORS

## 项目结构

```
429pm02/
├── app/
│   ├── __init__.py          # Flask应用工厂
│   ├── models/
│   │   ├── __init__.py      # 模型导出
│   │   └── models.py        # 数据模型定义
│   └── routes/
│       ├── __init__.py      # 路由导出
│       ├── user.py          # 用户认证路由
│       ├── community.py     # 社区管理路由
│       ├── food.py          # 美食发布路由
│       ├── exchange.py      # 交换请求路由
│       └── review.py        # 评价和安全协议路由
├── config.py                 # 配置文件
├── requirements.txt          # 依赖列表
├── run.py                   # 启动脚本
└── .env.example            # 环境变量示例
```

## 数据模型

- **Community**: 社区信息
- **User**: 用户信息
- **FoodPosting**: 美食发布
- **ExchangeRequest**: 交换请求
- **Review**: 评价
- **PointsTransaction**: 积分交易
- **FoodSafetyAgreement**: 食品安全承诺书

## API接口

### 用户认证
- `POST /api/users/register` - 用户注册
- `POST /api/users/login` - 用户登录
- `GET /api/users/profile` - 获取个人信息
- `PUT /api/users/profile` - 更新个人信息
- `POST /api/users/become-chef` - 成为厨艺达人

### 社区管理
- `GET /api/communities/` - 获取所有社区
- `GET /api/communities/nearby` - 获取附近社区
- `POST /api/communities/` - 创建社区
- `POST /api/communities/join/<id>` - 加入社区
- `GET /api/communities/members` - 获取社区成员
- `GET /api/communities/food-chefs` - 获取社区厨艺达人

### 美食发布
- `GET /api/foods/` - 获取社区美食列表
- `GET /api/foods/my` - 获取我的发布
- `POST /api/foods/` - 发布美食
- `GET /api/foods/<id>` - 获取美食详情
- `PUT /api/foods/<id>` - 更新美食信息
- `DELETE /api/foods/<id>` - 取消发布

### 交换请求
- `POST /api/exchanges/` - 创建交换请求
- `GET /api/exchanges/my` - 获取我的交换请求
- `GET /api/exchanges/received` - 获取收到的交换请求
- `POST /api/exchanges/<id>/accept` - 接受交换
- `POST /api/exchanges/<id>/reject` - 拒绝交换
- `POST /api/exchanges/<id>/cancel` - 取消请求
- `POST /api/exchanges/<id>/complete` - 完成交换

### 评价和安全协议
- `POST /api/reviews/` - 创建评价
- `GET /api/reviews/my` - 获取我的评价
- `GET /api/reviews/received` - 获取收到的评价
- `GET /api/reviews/food/<id>` - 获取美食评价
- `GET /api/reviews/user/<id>` - 获取用户评价
- `POST /api/reviews/safety-agreement` - 签署安全协议
- `GET /api/reviews/safety-agreement` - 获取我的安全协议

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 配置环境变量

复制 `.env.example` 为 `.env` 并修改配置：

```bash
cp .env.example .env
```

### 3. 初始化数据库

```bash
flask db init
flask db migrate
flask db upgrade
```

### 4. 运行服务

```bash
python run.py
```

服务将在 `http://localhost:5000` 启动。

### 5. API测试

访问 `http://localhost:5000/` 查看API信息。

## 使用流程示例

1. **用户注册** → 注册账号并登录
2. **加入社区** → 搜索附近社区并加入
3. **签署协议** → 签署食品安全承诺书
4. **成为达人** → 申请成为厨艺达人
5. **发布美食** → 发布今日余量美食（支持盲盒模式）
6. **邻居浏览** → 同社区用户查看美食列表
7. **发起交换** → 选择积分或礼物方式发起交换
8. **接受交换** → 厨艺达人接受交换请求
9. **线下交接** → 邻里间线下完成美食交接
10. **完成评价** → 双方确认完成并互相评价

## 特色设计

### 熟人社交模式
- 仅同社区可见，保证安全性
- 无现金交易，纯邻里互助
- 基于信任建立社区氛围

### 盲盒交换机制
- 增加趣味性，增加交换趣味性
- 盲盒类型：惊喜餐盒、素食盲盒、肉食盲盒、甜点盲盒、随机组合
- 神秘感，神秘感与期待

### 积分系统
- 新用户注册赠送100积分
- 交换美食获得积分
- 使用积分交换其他美食
- 形成社区内循环经济

### 食品安全保障
- 发布前必须签署承诺书
- 评价体系监督质量
- 邻里间相互信任机制

## License

MIT License
