/*
  # Mining Pool and Bitcoin Mining Schema

  1. New Tables
    - `mining_pools`
      - `id` (uuid, primary key)
      - `user_id` (uuid, references auth.users) - Pool owner
      - `pool_name` (text) - Pool identifier
      - `pool_address` (text) - Bitcoin payout address
      - `stratum_host` (text) - Stratum server host
      - `stratum_port` (integer) - Stratum server port
      - `difficulty` (numeric) - Current pool difficulty
      - `fee_percentage` (numeric) - Pool fee (0-100)
      - `total_hashrate` (bigint) - Combined hashrate in H/s
      - `blocks_found` (integer) - Total blocks mined
      - `total_paid_sats` (bigint) - Total satoshis paid out
      - `status` (text) - active, inactive, maintenance
      - `created_at` (timestamptz)
      - `updated_at` (timestamptz)

    - `miners`
      - `id` (uuid, primary key)
      - `pool_id` (uuid, references mining_pools)
      - `user_id` (uuid, references auth.users, nullable) - Miner owner if registered
      - `worker_name` (text) - Miner/worker identifier
      - `ip_address` (text) - Miner IP address
      - `port` (integer) - Connection port
      - `hashrate` (bigint) - Current hashrate in H/s
      - `shares_submitted` (bigint) - Total shares submitted
      - `shares_accepted` (bigint) - Accepted shares
      - `shares_rejected` (bigint) - Rejected shares
      - `earnings_sats` (bigint) - Total earned satoshis
      - `last_share_time` (timestamptz) - Last share submission
      - `connection_status` (text) - connected, disconnected, error
      - `connected_at` (timestamptz) - Connection start time
      - `disconnected_at` (timestamptz, nullable)
      - `created_at` (timestamptz)
      - `updated_at` (timestamptz)

    - `mining_shares`
      - `id` (uuid, primary key)
      - `pool_id` (uuid, references mining_pools)
      - `miner_id` (uuid, references miners)
      - `share_difficulty` (numeric) - Share difficulty
      - `share_hash` (text) - Share hash
      - `is_valid` (boolean) - Share validity
      - `is_block` (boolean) - Is this a block solution
      - `block_height` (bigint, nullable) - If block, its height
      - `reward_sats` (bigint, nullable) - Reward if block
      - `submitted_at` (timestamptz)

    - `mining_blocks`
      - `id` (uuid, primary key)
      - `pool_id` (uuid, references mining_pools)
      - `miner_id` (uuid, references miners) - Miner who found block
      - `block_height` (bigint) - Block height
      - `block_hash` (text, unique) - Block hash
      - `difficulty` (numeric) - Block difficulty
      - `reward_sats` (bigint) - Block reward
      - `confirmations` (integer) - Block confirmations
      - `status` (text) - pending, confirmed, orphaned
      - `found_at` (timestamptz)
      - `confirmed_at` (timestamptz, nullable)

    - `mining_payouts`
      - `id` (uuid, primary key)
      - `pool_id` (uuid, references mining_pools)
      - `miner_id` (uuid, references miners)
      - `amount_sats` (bigint) - Payout amount
      - `transaction_id` (text, nullable) - Bitcoin transaction ID
      - `address` (text) - Payout address
      - `status` (text) - pending, processing, completed, failed
      - `created_at` (timestamptz)
      - `processed_at` (timestamptz, nullable)

    - `pow_templates`
      - `id` (uuid, primary key)
      - `pool_id` (uuid, references mining_pools)
      - `template_id` (text, unique) - Template identifier
      - `version` (integer) - Block version
      - `previous_block_hash` (text) - Previous block hash
      - `merkle_root` (text) - Merkle root
      - `timestamp` (bigint) - Block timestamp
      - `bits` (text) - Difficulty target
      - `height` (bigint) - Block height
      - `coinbase_tx` (text) - Coinbase transaction
      - `transactions` (jsonb) - Block transactions
      - `is_active` (boolean) - Template active status
      - `created_at` (timestamptz)
      - `expires_at` (timestamptz)

  2. Security
    - Enable RLS on all tables
    - Pool owners can manage their pools
    - Users can view all pools and miners
    - Only authenticated users can create pools

  3. Indexes
    - Add indexes for performance
    - Miner lookups by pool and IP
    - Share and block queries
    - Payout tracking
*/

-- Create mining_pools table
CREATE TABLE IF NOT EXISTS mining_pools (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id uuid REFERENCES auth.users(id) ON DELETE CASCADE NOT NULL,
  pool_name text NOT NULL,
  pool_address text NOT NULL,
  stratum_host text DEFAULT 'localhost',
  stratum_port integer DEFAULT 3333,
  difficulty numeric DEFAULT 1.0,
  fee_percentage numeric DEFAULT 1.0,
  total_hashrate bigint DEFAULT 0,
  blocks_found integer DEFAULT 0,
  total_paid_sats bigint DEFAULT 0,
  status text DEFAULT 'active',
  created_at timestamptz DEFAULT now(),
  updated_at timestamptz DEFAULT now()
);

-- Create miners table
CREATE TABLE IF NOT EXISTS miners (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  pool_id uuid REFERENCES mining_pools(id) ON DELETE CASCADE NOT NULL,
  user_id uuid REFERENCES auth.users(id) ON DELETE SET NULL,
  worker_name text NOT NULL,
  ip_address text NOT NULL,
  port integer NOT NULL,
  hashrate bigint DEFAULT 0,
  shares_submitted bigint DEFAULT 0,
  shares_accepted bigint DEFAULT 0,
  shares_rejected bigint DEFAULT 0,
  earnings_sats bigint DEFAULT 0,
  last_share_time timestamptz,
  connection_status text DEFAULT 'connected',
  connected_at timestamptz DEFAULT now(),
  disconnected_at timestamptz,
  created_at timestamptz DEFAULT now(),
  updated_at timestamptz DEFAULT now()
);

-- Create mining_shares table
CREATE TABLE IF NOT EXISTS mining_shares (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  pool_id uuid REFERENCES mining_pools(id) ON DELETE CASCADE NOT NULL,
  miner_id uuid REFERENCES miners(id) ON DELETE CASCADE NOT NULL,
  share_difficulty numeric NOT NULL,
  share_hash text NOT NULL,
  is_valid boolean DEFAULT true,
  is_block boolean DEFAULT false,
  block_height bigint,
  reward_sats bigint,
  submitted_at timestamptz DEFAULT now()
);

-- Create mining_blocks table
CREATE TABLE IF NOT EXISTS mining_blocks (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  pool_id uuid REFERENCES mining_pools(id) ON DELETE CASCADE NOT NULL,
  miner_id uuid REFERENCES miners(id) ON DELETE SET NULL NOT NULL,
  block_height bigint NOT NULL,
  block_hash text UNIQUE NOT NULL,
  difficulty numeric NOT NULL,
  reward_sats bigint NOT NULL,
  confirmations integer DEFAULT 0,
  status text DEFAULT 'pending',
  found_at timestamptz DEFAULT now(),
  confirmed_at timestamptz
);

-- Create mining_payouts table
CREATE TABLE IF NOT EXISTS mining_payouts (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  pool_id uuid REFERENCES mining_pools(id) ON DELETE CASCADE NOT NULL,
  miner_id uuid REFERENCES miners(id) ON DELETE CASCADE NOT NULL,
  amount_sats bigint NOT NULL,
  transaction_id text,
  address text NOT NULL,
  status text DEFAULT 'pending',
  created_at timestamptz DEFAULT now(),
  processed_at timestamptz
);

-- Create pow_templates table
CREATE TABLE IF NOT EXISTS pow_templates (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  pool_id uuid REFERENCES mining_pools(id) ON DELETE CASCADE NOT NULL,
  template_id text UNIQUE NOT NULL,
  version integer NOT NULL,
  previous_block_hash text NOT NULL,
  merkle_root text NOT NULL,
  timestamp bigint NOT NULL,
  bits text NOT NULL,
  height bigint NOT NULL,
  coinbase_tx text NOT NULL,
  transactions jsonb DEFAULT '[]',
  is_active boolean DEFAULT true,
  created_at timestamptz DEFAULT now(),
  expires_at timestamptz NOT NULL
);

-- Enable RLS
ALTER TABLE mining_pools ENABLE ROW LEVEL SECURITY;
ALTER TABLE miners ENABLE ROW LEVEL SECURITY;
ALTER TABLE mining_shares ENABLE ROW LEVEL SECURITY;
ALTER TABLE mining_blocks ENABLE ROW LEVEL SECURITY;
ALTER TABLE mining_payouts ENABLE ROW LEVEL SECURITY;
ALTER TABLE pow_templates ENABLE ROW LEVEL SECURITY;

-- Mining pools policies
CREATE POLICY "Anyone can view mining pools"
  ON mining_pools FOR SELECT
  TO authenticated
  USING (true);

CREATE POLICY "Users can create own pools"
  ON mining_pools FOR INSERT
  TO authenticated
  WITH CHECK (auth.uid() = user_id);

CREATE POLICY "Pool owners can update own pools"
  ON mining_pools FOR UPDATE
  TO authenticated
  USING (auth.uid() = user_id)
  WITH CHECK (auth.uid() = user_id);

CREATE POLICY "Pool owners can delete own pools"
  ON mining_pools FOR DELETE
  TO authenticated
  USING (auth.uid() = user_id);

-- Miners policies
CREATE POLICY "Anyone can view miners"
  ON miners FOR SELECT
  TO authenticated
  USING (true);

CREATE POLICY "Pool owners can create miners"
  ON miners FOR INSERT
  TO authenticated
  WITH CHECK (
    EXISTS (
      SELECT 1 FROM mining_pools
      WHERE mining_pools.id = pool_id
      AND mining_pools.user_id = auth.uid()
    )
  );

CREATE POLICY "Pool owners can update miners"
  ON miners FOR UPDATE
  TO authenticated
  USING (
    EXISTS (
      SELECT 1 FROM mining_pools
      WHERE mining_pools.id = pool_id
      AND mining_pools.user_id = auth.uid()
    )
  )
  WITH CHECK (
    EXISTS (
      SELECT 1 FROM mining_pools
      WHERE mining_pools.id = pool_id
      AND mining_pools.user_id = auth.uid()
    )
  );

-- Mining shares policies
CREATE POLICY "Anyone can view shares"
  ON mining_shares FOR SELECT
  TO authenticated
  USING (true);

CREATE POLICY "Pool owners can create shares"
  ON mining_shares FOR INSERT
  TO authenticated
  WITH CHECK (
    EXISTS (
      SELECT 1 FROM mining_pools
      WHERE mining_pools.id = pool_id
      AND mining_pools.user_id = auth.uid()
    )
  );

-- Mining blocks policies
CREATE POLICY "Anyone can view blocks"
  ON mining_blocks FOR SELECT
  TO authenticated
  USING (true);

CREATE POLICY "Pool owners can create blocks"
  ON mining_blocks FOR INSERT
  TO authenticated
  WITH CHECK (
    EXISTS (
      SELECT 1 FROM mining_pools
      WHERE mining_pools.id = pool_id
      AND mining_pools.user_id = auth.uid()
    )
  );

CREATE POLICY "Pool owners can update blocks"
  ON mining_blocks FOR UPDATE
  TO authenticated
  USING (
    EXISTS (
      SELECT 1 FROM mining_pools
      WHERE mining_pools.id = pool_id
      AND mining_pools.user_id = auth.uid()
    )
  )
  WITH CHECK (
    EXISTS (
      SELECT 1 FROM mining_pools
      WHERE mining_pools.id = pool_id
      AND mining_pools.user_id = auth.uid()
    )
  );

-- Mining payouts policies
CREATE POLICY "Anyone can view payouts"
  ON mining_payouts FOR SELECT
  TO authenticated
  USING (true);

CREATE POLICY "Pool owners can create payouts"
  ON mining_payouts FOR INSERT
  TO authenticated
  WITH CHECK (
    EXISTS (
      SELECT 1 FROM mining_pools
      WHERE mining_pools.id = pool_id
      AND mining_pools.user_id = auth.uid()
    )
  );

CREATE POLICY "Pool owners can update payouts"
  ON mining_payouts FOR UPDATE
  TO authenticated
  USING (
    EXISTS (
      SELECT 1 FROM mining_pools
      WHERE mining_pools.id = pool_id
      AND mining_pools.user_id = auth.uid()
    )
  )
  WITH CHECK (
    EXISTS (
      SELECT 1 FROM mining_pools
      WHERE mining_pools.id = pool_id
      AND mining_pools.user_id = auth.uid()
    )
  );

-- PoW templates policies
CREATE POLICY "Anyone can view templates"
  ON pow_templates FOR SELECT
  TO authenticated
  USING (true);

CREATE POLICY "Pool owners can create templates"
  ON pow_templates FOR INSERT
  TO authenticated
  WITH CHECK (
    EXISTS (
      SELECT 1 FROM mining_pools
      WHERE mining_pools.id = pool_id
      AND mining_pools.user_id = auth.uid()
    )
  );

CREATE POLICY "Pool owners can update templates"
  ON pow_templates FOR UPDATE
  TO authenticated
  USING (
    EXISTS (
      SELECT 1 FROM mining_pools
      WHERE mining_pools.id = pool_id
      AND mining_pools.user_id = auth.uid()
    )
  )
  WITH CHECK (
    EXISTS (
      SELECT 1 FROM mining_pools
      WHERE mining_pools.id = pool_id
      AND mining_pools.user_id = auth.uid()
    )
  );

-- Create indexes
CREATE INDEX IF NOT EXISTS idx_mining_pools_user_id ON mining_pools(user_id);
CREATE INDEX IF NOT EXISTS idx_mining_pools_status ON mining_pools(status);
CREATE INDEX IF NOT EXISTS idx_miners_pool_id ON miners(pool_id);
CREATE INDEX IF NOT EXISTS idx_miners_ip_address ON miners(ip_address);
CREATE INDEX IF NOT EXISTS idx_miners_connection_status ON miners(connection_status);
CREATE INDEX IF NOT EXISTS idx_mining_shares_pool_id ON mining_shares(pool_id);
CREATE INDEX IF NOT EXISTS idx_mining_shares_miner_id ON mining_shares(miner_id);
CREATE INDEX IF NOT EXISTS idx_mining_shares_submitted_at ON mining_shares(submitted_at);
CREATE INDEX IF NOT EXISTS idx_mining_blocks_pool_id ON mining_blocks(pool_id);
CREATE INDEX IF NOT EXISTS idx_mining_blocks_status ON mining_blocks(status);
CREATE INDEX IF NOT EXISTS idx_mining_payouts_pool_id ON mining_payouts(pool_id);
CREATE INDEX IF NOT EXISTS idx_mining_payouts_miner_id ON mining_payouts(miner_id);
CREATE INDEX IF NOT EXISTS idx_mining_payouts_status ON mining_payouts(status);
CREATE INDEX IF NOT EXISTS idx_pow_templates_pool_id ON pow_templates(pool_id);
CREATE INDEX IF NOT EXISTS idx_pow_templates_is_active ON pow_templates(is_active);
