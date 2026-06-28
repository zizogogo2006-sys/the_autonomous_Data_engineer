from src.models import TableSchema, ColumnSchema

def test_schema_model():
    schema = TableSchema(
        table_name="users",
        columns=[ColumnSchema(name="id", sql_type="INTEGER", description="Primary key")]
    )
    assert schema.table_name == "users"
    assert len(schema.columns) == 1
