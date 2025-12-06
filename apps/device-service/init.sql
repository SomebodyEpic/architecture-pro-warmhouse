-- Create enum types
DO $$ BEGIN
    CREATE TYPE device_status AS ENUM ('active', 'inactive', 'error', 'maintenance');
EXCEPTION
    WHEN duplicate_object THEN null;
END $$;

DO $$ BEGIN
    CREATE TYPE device_category AS ENUM ('climate', 'lighting', 'security', 'gates', 'sensors');
EXCEPTION
    WHEN duplicate_object THEN null;
END $$;

-- Create device_types table
CREATE TABLE IF NOT EXISTS device_types (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(50) NOT NULL,
    code VARCHAR(30) NOT NULL UNIQUE,
    description TEXT,
    category device_category NOT NULL,
    icon VARCHAR(100),
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW()
);

-- Create devices table
CREATE TABLE IF NOT EXISTS devices (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    type_id UUID NOT NULL REFERENCES device_types(id),
    house_id UUID NOT NULL,
    room_id UUID,
    name VARCHAR(100) NOT NULL,
    serial_number VARCHAR(100) NOT NULL UNIQUE,
    manufacturer VARCHAR(100),
    model VARCHAR(100),
    firmware_version VARCHAR(50),
    status device_status NOT NULL DEFAULT 'inactive',
    is_online BOOLEAN NOT NULL DEFAULT false,
    last_seen_at TIMESTAMP WITH TIME ZONE,
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE
);

-- Create device_states table
CREATE TABLE IF NOT EXISTS device_states (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    device_id UUID NOT NULL UNIQUE REFERENCES devices(id) ON DELETE CASCADE,
    is_on BOOLEAN NOT NULL DEFAULT false,
    properties JSONB DEFAULT '{}',
    updated_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW()
);

-- Create indexes
CREATE INDEX IF NOT EXISTS idx_devices_house_id ON devices(house_id);
CREATE INDEX IF NOT EXISTS idx_devices_type_id ON devices(type_id);
CREATE INDEX IF NOT EXISTS idx_devices_status ON devices(status);
CREATE INDEX IF NOT EXISTS idx_device_states_device_id ON device_states(device_id);

-- Insert default device types
INSERT INTO device_types (name, code, description, category) VALUES
    ('Термостат', 'thermostat', 'Устройство для управления температурой', 'climate'),
    ('Датчик температуры', 'temperature_sensor', 'Датчик измерения температуры', 'sensors'),
    ('Умная лампа', 'smart_light', 'Управляемое освещение', 'lighting'),
    ('Умные ворота', 'smart_gate', 'Автоматические ворота', 'gates'),
    ('Камера наблюдения', 'camera', 'IP-камера для видеонаблюдения', 'security'),
    ('Датчик движения', 'motion_sensor', 'Датчик обнаружения движения', 'sensors')
ON CONFLICT (code) DO NOTHING;
