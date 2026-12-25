from datetime import datetime, timezone

from app import db


class Scan(db.Model):
    __tablename__ = "scans"

    id = db.Column(db.BigInteger().with_variant(db.Integer, "sqlite"), primary_key=True, autoincrement=True)
    user_id = db.Column(db.BigInteger().with_variant(db.Integer, "sqlite"), db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    submitted_url = db.Column(db.Text, nullable=False)
    normalized_url = db.Column(db.Text, nullable=False)
    classification = db.Column(db.String(20), nullable=False, index=True)
    risk_score = db.Column(db.Integer, nullable=False)
    model_confidence = db.Column(db.Numeric(5, 4), nullable=False)
    model_version_id = db.Column(db.BigInteger, nullable=True)
    status = db.Column(db.String(30), nullable=False, default="completed")
    created_at = db.Column(
        db.DateTime,
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
        index=True,
    )

    user = db.relationship("User", back_populates="scans")
    features = db.relationship("ScanFeature", back_populates="scan", cascade="all, delete-orphan")
    explanations = db.relationship("ScanExplanation", back_populates="scan", cascade="all, delete-orphan")


class ScanFeature(db.Model):
    __tablename__ = "scan_features"

    id = db.Column(db.BigInteger().with_variant(db.Integer, "sqlite"), primary_key=True, autoincrement=True)
    scan_id = db.Column(db.BigInteger().with_variant(db.Integer, "sqlite"), db.ForeignKey("scans.id", ondelete="CASCADE"), nullable=False, index=True)
    feature_name = db.Column(db.String(100), nullable=False)
    feature_value = db.Column(db.Numeric(20, 6), nullable=True)
    feature_text = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, nullable=False, default=lambda: datetime.now(timezone.utc))

    scan = db.relationship("Scan", back_populates="features")


class ScanExplanation(db.Model):
    __tablename__ = "scan_explanations"

    id = db.Column(db.BigInteger().with_variant(db.Integer, "sqlite"), primary_key=True, autoincrement=True)
    scan_id = db.Column(db.BigInteger().with_variant(db.Integer, "sqlite"), db.ForeignKey("scans.id", ondelete="CASCADE"), nullable=False, index=True)
    feature_name = db.Column(db.String(100), nullable=False)
    contribution = db.Column(db.Numeric(12, 6), nullable=False)
    direction = db.Column(db.String(20), nullable=False)
    explanation = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, nullable=False, default=lambda: datetime.now(timezone.utc))

    scan = db.relationship("Scan", back_populates="explanations")
