"""AutoBI AI Data Analyst Agent.

An agentic layer over the deterministic query engine: the LLM plans a multi-step
analysis by choosing parameterised *tools* (wrappers over `DatasetQuery`), reads
each computed result, and decides whether to drill deeper. The model decides what
to run and how to interpret it; DuckDB / Python compute every number, and the
agent never writes raw SQL.
"""
