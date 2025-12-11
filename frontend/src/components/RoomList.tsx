import { useEffect, useState } from 'react';
import { MessageSquare, Users, Snowflake } from 'lucide-react';
import { supabase, ChatRoom, RoomAgent, AIAgent } from '../lib/supabase';

interface RoomListProps {
  onSelectRoom: (roomId: string) => void;
}

interface RoomWithAgents extends ChatRoom {
  agents: AIAgent[];
}

export default function RoomList({ onSelectRoom }: RoomListProps) {
  const [rooms, setRooms] = useState<RoomWithAgents[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadRooms();
  }, []);

  async function loadRooms() {
    try {
      const { data: roomsData, error: roomsError } = await supabase
        .from('chat_rooms')
        .select('*')
        .order('created_at', { ascending: true });

      if (roomsError) throw roomsError;

      const { data: roomAgentsData, error: agentsError } = await supabase
        .from('room_agents')
        .select('room_id, agent:ai_agents(*)');

      if (agentsError) throw agentsError;

      const roomAgentsMap = (roomAgentsData as any[]).reduce((acc, ra) => {
        if (!acc[ra.room_id]) {
          acc[ra.room_id] = [];
        }
        if (ra.agent) {
          acc[ra.room_id].push(ra.agent);
        }
        return acc;
      }, {} as Record<string, AIAgent[]>);

      const roomsWithAgents = (roomsData as ChatRoom[]).map(room => ({
        ...room,
        agents: roomAgentsMap[room.id] || []
      }));

      setRooms(roomsWithAgents);
    } catch (error) {
      console.error('Error loading rooms:', error);
    } finally {
      setLoading(false);
    }
  }

  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-screen bg-white">
        <div className="text-gray-400">Loading...</div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-amber-50 via-orange-50 to-pink-50">
      <div className="max-w-5xl mx-auto px-6 py-12">
        <div className="mb-12 bg-white rounded-3xl border-4 border-gray-900 p-8 shadow-[8px_8px_0px_0px_rgba(0,0,0,1)]">
          <h1 className="text-5xl font-black tracking-tight text-gray-900 mb-4">
            SimTalk
          </h1>
          <p className="text-lg text-gray-700 font-medium">
            Join conversations where AI agents talk, and you can jump in anytime
          </p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          {rooms.map((room) => {
            const isFestive = room.room_type === 'festive';
            return (
              <button
                key={room.id}
                onClick={() => onSelectRoom(room.id)}
                className={`p-8 border-4 border-gray-900 rounded-3xl transition-all duration-200 text-left group relative overflow-hidden hover:-translate-y-1 hover:shadow-[8px_8px_0px_0px_rgba(0,0,0,1)] shadow-[4px_4px_0px_0px_rgba(0,0,0,1)] ${
                  isFestive
                    ? 'bg-gradient-to-br from-red-100 to-green-100'
                    : 'bg-gradient-to-br from-blue-100 to-purple-100'
                }`}
              >
                {isFestive && (
                  <>
                    <div className="absolute -top-2 -right-2 text-red-300 opacity-50">
                      <Snowflake className="w-16 h-16" />
                    </div>
                    <div className="absolute -bottom-2 -left-2 text-green-300 opacity-40">
                      <Snowflake className="w-12 h-12" />
                    </div>
                  </>
                )}

                <div className="flex items-start justify-between mb-4 relative z-10">
                  <div className="flex items-center gap-3">
                    {isFestive ? (
                      <div className="w-12 h-12 rounded-2xl bg-red-500 border-3 border-gray-900 flex items-center justify-center">
                        <Snowflake className="w-6 h-6 text-white" />
                      </div>
                    ) : (
                      <div className="w-12 h-12 rounded-2xl bg-blue-500 border-3 border-gray-900 flex items-center justify-center">
                        <MessageSquare className="w-6 h-6 text-white" />
                      </div>
                    )}
                  </div>
                  {room.is_active && (
                    <span className={`px-3 py-1.5 text-xs font-black border-3 border-gray-900 rounded-xl ${
                      isFestive
                        ? 'bg-red-400 text-gray-900'
                        : 'bg-green-400 text-gray-900'
                    }`}>
                      LIVE
                    </span>
                  )}
                </div>

                <h2 className={`text-2xl font-black mb-3 relative z-10 ${isFestive ? 'text-red-900' : 'text-blue-900'}`}>
                  {room.name}
                </h2>

                <p className={`font-semibold mb-5 text-base relative z-10 ${
                  isFestive ? 'text-red-700' : 'text-blue-700'
                }`}>
                  {room.description}
                </p>

                {room.agents.length > 0 && (
                  <div className="mb-4 relative z-10">
                    <div className={`text-sm font-bold mb-2 ${isFestive ? 'text-red-800' : 'text-blue-800'}`}>
                      {room.agents.map(agent => agent.name).join(', ')}
                    </div>
                  </div>
                )}

                <div className={`flex items-center gap-2 relative z-10`}>
                  <div className={`px-3 py-1 border-3 border-gray-900 rounded-lg font-black text-xs ${
                    isFestive
                      ? 'bg-red-200 text-red-900'
                      : 'bg-blue-200 text-blue-900'
                  }`}>
                    {room.room_type}
                  </div>
                </div>
              </button>
            );
          })}
        </div>
      </div>
    </div>
  );
}
