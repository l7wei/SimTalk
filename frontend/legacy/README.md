# Legacy Files

This directory contains files from the previous version of the project that are no longer used but kept for reference.

## Supabase Migrations

The `supabase/` directory contains PostgreSQL migration files that were used when the project was using Supabase as the backend.

These migrations have been replaced by MongoDB collections in the new architecture. See `backend/database.py` for the MongoDB implementation.

### Migration Mapping

The old Supabase schema has been mapped to MongoDB as follows:

| Supabase Table | MongoDB Collection | Notes |
|----------------|-------------------|-------|
| chat_rooms | chat_rooms | Identical structure |
| ai_agents | ai_agents | Identical structure |
| room_agents | room_agents | Junction table |
| messages | messages | Added user_profile_id field |
| user_profiles | user_profiles | Identical structure |

### Reference

These files are kept for reference purposes:
- To understand the original data model
- For potential future migrations
- As documentation of the project evolution

Do not use these files in the current project setup.
