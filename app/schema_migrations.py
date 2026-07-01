from sqlalchemy import inspect, text


def ensure_runtime_columns(engine):
    inspector = inspect(engine)

    if inspector.has_table("user_settings"):
        _add_missing_column(
            engine,
            inspector,
            "user_settings",
            "ai_provider",
            "VARCHAR DEFAULT 'openai'",
        )
        _add_missing_column(
            engine,
            inspector,
            "user_settings",
            "openai_api_key",
            "VARCHAR",
        )
        _add_missing_column(
            engine,
            inspector,
            "user_settings",
            "openai_model",
            "VARCHAR",
        )
        _add_missing_column(
            engine,
            inspector,
            "user_settings",
            "gemini_api_key",
            "VARCHAR",
        )
        _add_missing_column(
            engine,
            inspector,
            "user_settings",
            "gemini_model",
            "VARCHAR",
        )

    inspector = inspect(engine)

    if inspector.has_table("routines"):
        _add_missing_column(
            engine,
            inspector,
            "routines",
            "ai_enabled",
            "BOOLEAN DEFAULT FALSE",
        )
        _add_missing_column(
            engine,
            inspector,
            "routines",
            "ai_instruction",
            "TEXT",
        )


def _add_missing_column(engine, inspector, table_name, column_name, column_type):
    existing_columns = {
        column["name"]
        for column in inspector.get_columns(table_name)
    }

    if column_name in existing_columns:
        return

    with engine.begin() as connection:
        connection.execute(
            text(f"ALTER TABLE {table_name} ADD COLUMN {column_name} {column_type}")
        )
