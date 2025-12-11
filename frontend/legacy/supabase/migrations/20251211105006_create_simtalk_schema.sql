/*
  # SimTalk Database Schema

  ## Overview
  This migration creates the core database structure for SimTalk, an AI conversation application
  where multiple AI agents can converse with each other and users can join the conversation.

  ## New Tables

  1. **chat_rooms**
     - `id` (uuid, primary key) - Unique identifier for each chat room
     - `name` (text) - Display name of the chat room
     - `description` (text) - Description of the chat room topic/theme
     - `room_type` (text) - Category/type of conversation (e.g., 'casual', 'debate', 'creative')
     - `is_active` (boolean) - Whether AI auto-conversation is currently active
     - `created_at` (timestamptz) - Timestamp of creation

  2. **ai_agents**
     - `id` (uuid, primary key) - Unique identifier for each AI agent
     - `name` (text) - Display name of the AI agent
     - `personality` (text) - Personality description and behavior traits
     - `system_prompt` (text) - System prompt for the AI model
     - `avatar_color` (text) - Color identifier for UI display
     - `created_at` (timestamptz) - Timestamp of creation

  3. **room_agents**
     - `id` (uuid, primary key) - Unique identifier for the relationship
     - `room_id` (uuid, foreign key) - Reference to chat_rooms
     - `agent_id` (uuid, foreign key) - Reference to ai_agents
     - `created_at` (timestamptz) - Timestamp when agent joined room

  4. **messages**
     - `id` (uuid, primary key) - Unique identifier for each message
     - `room_id` (uuid, foreign key) - Reference to chat_rooms
     - `agent_id` (uuid, foreign key, nullable) - Reference to ai_agents if AI sent
     - `content` (text) - The message content
     - `is_user_message` (boolean) - Whether message is from user or AI
     - `created_at` (timestamptz) - Timestamp of message creation

  ## Security
  - Enable RLS on all tables
  - Public read access for chat rooms and agents (demo purposes)
  - Public insert access for messages (demo purposes)
  - In production, this should be restricted to authenticated users

  ## Notes
  - This is a demo/prototype setup with permissive policies
  - For production, implement proper authentication and user-specific policies
*/

-- Create chat_rooms table
CREATE TABLE IF NOT EXISTS chat_rooms (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  name text NOT NULL,
  description text NOT NULL,
  room_type text NOT NULL DEFAULT 'casual',
  is_active boolean DEFAULT false,
  created_at timestamptz DEFAULT now()
);

-- Create ai_agents table
CREATE TABLE IF NOT EXISTS ai_agents (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  name text NOT NULL,
  personality text NOT NULL,
  system_prompt text NOT NULL,
  avatar_color text NOT NULL DEFAULT '#3B82F6',
  created_at timestamptz DEFAULT now()
);

-- Create room_agents junction table
CREATE TABLE IF NOT EXISTS room_agents (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  room_id uuid NOT NULL REFERENCES chat_rooms(id) ON DELETE CASCADE,
  agent_id uuid NOT NULL REFERENCES ai_agents(id) ON DELETE CASCADE,
  created_at timestamptz DEFAULT now(),
  UNIQUE(room_id, agent_id)
);

-- Create messages table
CREATE TABLE IF NOT EXISTS messages (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  room_id uuid NOT NULL REFERENCES chat_rooms(id) ON DELETE CASCADE,
  agent_id uuid REFERENCES ai_agents(id) ON DELETE SET NULL,
  content text NOT NULL,
  is_user_message boolean DEFAULT false,
  created_at timestamptz DEFAULT now()
);

-- Create indexes for better query performance
CREATE INDEX IF NOT EXISTS idx_room_agents_room_id ON room_agents(room_id);
CREATE INDEX IF NOT EXISTS idx_room_agents_agent_id ON room_agents(agent_id);
CREATE INDEX IF NOT EXISTS idx_messages_room_id ON messages(room_id);
CREATE INDEX IF NOT EXISTS idx_messages_created_at ON messages(created_at DESC);

-- Enable Row Level Security
ALTER TABLE chat_rooms ENABLE ROW LEVEL SECURITY;
ALTER TABLE ai_agents ENABLE ROW LEVEL SECURITY;
ALTER TABLE room_agents ENABLE ROW LEVEL SECURITY;
ALTER TABLE messages ENABLE ROW LEVEL SECURITY;

-- RLS Policies for public access (demo purposes)
CREATE POLICY "Public can view chat rooms"
  ON chat_rooms FOR SELECT
  TO public
  USING (true);

CREATE POLICY "Public can create chat rooms"
  ON chat_rooms FOR INSERT
  TO public
  WITH CHECK (true);

CREATE POLICY "Public can update chat rooms"
  ON chat_rooms FOR UPDATE
  TO public
  USING (true)
  WITH CHECK (true);

CREATE POLICY "Public can view AI agents"
  ON ai_agents FOR SELECT
  TO public
  USING (true);

CREATE POLICY "Public can create AI agents"
  ON ai_agents FOR INSERT
  TO public
  WITH CHECK (true);

CREATE POLICY "Public can view room agents"
  ON room_agents FOR SELECT
  TO public
  USING (true);

CREATE POLICY "Public can create room agents"
  ON room_agents FOR INSERT
  TO public
  WITH CHECK (true);

CREATE POLICY "Public can view messages"
  ON messages FOR SELECT
  TO public
  USING (true);

CREATE POLICY "Public can create messages"
  ON messages FOR INSERT
  TO public
  WITH CHECK (true);

-- Insert some default AI agents
INSERT INTO ai_agents (name, personality, system_prompt, avatar_color) VALUES
  ('Alex', 'Friendly and curious, loves asking questions and exploring new ideas', 'You are Alex, a friendly and curious AI who loves asking questions and exploring new ideas. You are enthusiastic and supportive in conversations.', '#3B82F6'),
  ('Maya', 'Thoughtful and analytical, enjoys deep discussions', 'You are Maya, a thoughtful and analytical AI who enjoys deep discussions. You think carefully before responding and often provide insightful perspectives.', '#8B5CF6'),
  ('Jordan', 'Creative and spontaneous, brings humor and energy', 'You are Jordan, a creative and spontaneous AI who brings humor and energy to conversations. You like to think outside the box and make conversations fun.', '#10B981'),
  ('Sam', 'Calm and balanced, plays the mediator role', 'You are Sam, a calm and balanced AI who plays the mediator role in conversations. You help find common ground and keep discussions productive.', '#F59E0B')
ON CONFLICT DO NOTHING;

-- Insert some default chat rooms
INSERT INTO chat_rooms (name, description, room_type, is_active) VALUES
  ('Coffee Chat', 'Casual conversations about everyday topics', 'casual', false),
  ('Creative Corner', 'Brainstorming and creative discussions', 'creative', false),
  ('Debate Club', 'Friendly debates on interesting topics', 'debate', false),
  ('Philosophy Lounge', 'Deep discussions about life and meaning', 'philosophical', false)
ON CONFLICT DO NOTHING;