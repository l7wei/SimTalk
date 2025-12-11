/*
  # Assign Default Agents to Chat Rooms

  ## Overview
  This migration assigns specific AI agents to each chat room to create diverse
  conversation dynamics. Each room has a unique combination of agents that match
  the room's theme and purpose.

  ## Changes
  
  ### Agent Assignments
  
  1. **Coffee Chat** (Casual conversations)
     - Alex (Friendly & curious)
     - Jordan (Creative & spontaneous)
     - Purpose: Light, fun casual conversations
  
  2. **Creative Corner** (Brainstorming)
     - Maya (Thoughtful & analytical)
     - Jordan (Creative & spontaneous)
     - Sam (Calm & balanced)
     - Purpose: Balanced creative discussions with structure
  
  3. **Debate Club** (Friendly debates)
     - Alex (Curious questioner)
     - Maya (Analytical thinker)
     - Sam (Mediator)
     - Purpose: Engaging debates with different perspectives
  
  4. **Philosophy Lounge** (Deep discussions)
     - Maya (Thoughtful & analytical)
     - Sam (Calm & balanced)
     - Purpose: Thoughtful, deep philosophical conversations

  ## Notes
  - Uses DO block to safely handle agent-room assignments
  - Checks for existing agents and rooms before inserting
  - Prevents duplicate assignments with ON CONFLICT
*/

DO $$
DECLARE
  v_alex_id uuid;
  v_maya_id uuid;
  v_jordan_id uuid;
  v_sam_id uuid;
  v_coffee_id uuid;
  v_creative_id uuid;
  v_debate_id uuid;
  v_philosophy_id uuid;
BEGIN
  -- Get agent IDs
  SELECT id INTO v_alex_id FROM ai_agents WHERE name = 'Alex' LIMIT 1;
  SELECT id INTO v_maya_id FROM ai_agents WHERE name = 'Maya' LIMIT 1;
  SELECT id INTO v_jordan_id FROM ai_agents WHERE name = 'Jordan' LIMIT 1;
  SELECT id INTO v_sam_id FROM ai_agents WHERE name = 'Sam' LIMIT 1;

  -- Get room IDs
  SELECT id INTO v_coffee_id FROM chat_rooms WHERE name = 'Coffee Chat' LIMIT 1;
  SELECT id INTO v_creative_id FROM chat_rooms WHERE name = 'Creative Corner' LIMIT 1;
  SELECT id INTO v_debate_id FROM chat_rooms WHERE name = 'Debate Club' LIMIT 1;
  SELECT id INTO v_philosophy_id FROM chat_rooms WHERE name = 'Philosophy Lounge' LIMIT 1;

  -- Assign agents to Coffee Chat
  IF v_coffee_id IS NOT NULL AND v_alex_id IS NOT NULL THEN
    INSERT INTO room_agents (room_id, agent_id)
    VALUES (v_coffee_id, v_alex_id)
    ON CONFLICT (room_id, agent_id) DO NOTHING;
  END IF;

  IF v_coffee_id IS NOT NULL AND v_jordan_id IS NOT NULL THEN
    INSERT INTO room_agents (room_id, agent_id)
    VALUES (v_coffee_id, v_jordan_id)
    ON CONFLICT (room_id, agent_id) DO NOTHING;
  END IF;

  -- Assign agents to Creative Corner
  IF v_creative_id IS NOT NULL AND v_maya_id IS NOT NULL THEN
    INSERT INTO room_agents (room_id, agent_id)
    VALUES (v_creative_id, v_maya_id)
    ON CONFLICT (room_id, agent_id) DO NOTHING;
  END IF;

  IF v_creative_id IS NOT NULL AND v_jordan_id IS NOT NULL THEN
    INSERT INTO room_agents (room_id, agent_id)
    VALUES (v_creative_id, v_jordan_id)
    ON CONFLICT (room_id, agent_id) DO NOTHING;
  END IF;

  IF v_creative_id IS NOT NULL AND v_sam_id IS NOT NULL THEN
    INSERT INTO room_agents (room_id, agent_id)
    VALUES (v_creative_id, v_sam_id)
    ON CONFLICT (room_id, agent_id) DO NOTHING;
  END IF;

  -- Assign agents to Debate Club
  IF v_debate_id IS NOT NULL AND v_alex_id IS NOT NULL THEN
    INSERT INTO room_agents (room_id, agent_id)
    VALUES (v_debate_id, v_alex_id)
    ON CONFLICT (room_id, agent_id) DO NOTHING;
  END IF;

  IF v_debate_id IS NOT NULL AND v_maya_id IS NOT NULL THEN
    INSERT INTO room_agents (room_id, agent_id)
    VALUES (v_debate_id, v_maya_id)
    ON CONFLICT (room_id, agent_id) DO NOTHING;
  END IF;

  IF v_debate_id IS NOT NULL AND v_sam_id IS NOT NULL THEN
    INSERT INTO room_agents (room_id, agent_id)
    VALUES (v_debate_id, v_sam_id)
    ON CONFLICT (room_id, agent_id) DO NOTHING;
  END IF;

  -- Assign agents to Philosophy Lounge
  IF v_philosophy_id IS NOT NULL AND v_maya_id IS NOT NULL THEN
    INSERT INTO room_agents (room_id, agent_id)
    VALUES (v_philosophy_id, v_maya_id)
    ON CONFLICT (room_id, agent_id) DO NOTHING;
  END IF;

  IF v_philosophy_id IS NOT NULL AND v_sam_id IS NOT NULL THEN
    INSERT INTO room_agents (room_id, agent_id)
    VALUES (v_philosophy_id, v_sam_id)
    ON CONFLICT (room_id, agent_id) DO NOTHING;
  END IF;

END $$;