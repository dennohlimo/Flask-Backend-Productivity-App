from marshmallow import Schema, fields, validate

class UserSchema(Schema):
    id = fields.Integer(dump_only=True)
    username = fields.String(required=True , validate=validate.Length(min=3, max=30))
    email = fields.Email(required=True, validate=validate.Length(max=50))

class StudyLogSchema(Schema):
    id = fields.Integer(dump_only=True)
    topic = fields.String(required=True, validate=validate.Length(min=1, max=50))
    summary = fields.String(required=True, validate=validate.Length(min=1))
    user_id = fields.Integer(dump_only=True)