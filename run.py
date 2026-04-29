from app import create_app, db
from app.models import Community, User, FoodSafetyAgreement, FoodPosting, ExchangeRequest, Review, PointsTransaction

app = create_app()


@app.shell_context_processor
def make_shell_context():
    return {
        'db': db,
        'Community': Community,
        'User': User,
        'FoodSafetyAgreement': FoodSafetyAgreement,
        'FoodPosting': FoodPosting,
        'ExchangeRequest': ExchangeRequest,
        'Review': Review,
        'PointsTransaction': PointsTransaction
    }


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
