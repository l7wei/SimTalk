/*
  # Create User Profiles Table

  1. New Tables
    - `user_profiles`
      - `id` (uuid, primary key) - Unique identifier for each user profile
      - `name` (text) - User's display name
      - `interests` (text array) - List of user's interests/hobbies
      - `occupation` (text) - User's job or profession
      - `bio` (text, optional) - Additional information about the user
      - `created_at` (timestamptz) - When the profile was created
      - `updated_at` (timestamptz) - When the profile was last updated

  2. Security
    - Enable RLS on `user_profiles` table
    - No authentication required as this is a demo app
    - Anyone can create and read profiles

  3. Notes
    - This table stores user profile information to personalize AI conversations
    - Interests are stored as an array to allow multiple values
    - Profile data will be used by AI agents to make conversations more relevant
*/

CREATE TABLE IF NOT EXISTS user_profiles (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  name text NOT NULL,
  interests text[] DEFAULT '{}',
  occupation text DEFAULT '',
  bio text DEFAULT '',
  created_at timestamptz DEFAULT now(),
  updated_at timestamptz DEFAULT now()
);

ALTER TABLE user_profiles ENABLE ROW LEVEL SECURITY;

CREATE POLICY "Anyone can create profiles"
  ON user_profiles
  FOR INSERT
  TO anon
  WITH CHECK (true);

CREATE POLICY "Anyone can read profiles"
  ON user_profiles
  FOR SELECT
  TO anon
  USING (true);

CREATE POLICY "Anyone can update profiles"
  ON user_profiles
  FOR UPDATE
  TO anon
  USING (true)
  WITH CHECK (true);