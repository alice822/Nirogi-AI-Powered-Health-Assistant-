"""Nirogi's agent: deterministic tools plus a planner that decides which to use.

Today the planner is rule-based. A pretrained language model can replace it
later behind the same `respond()` call; the tools and the safety check stay.
"""
