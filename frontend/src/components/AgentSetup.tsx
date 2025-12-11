import { useEffect, useState } from 'react';
import { ArrowRight, Check, Plus, X } from 'lucide-react';
import { supabase, AIAgent } from '../lib/supabase';

interface AgentSetupProps {
  roomId: string;
  onComplete: () => void;
  onBack: () => void;
}

export default function AgentSetup({ roomId, onComplete, onBack }: AgentSetupProps) {
  const [agents, setAgents] = useState<AIAgent[]>([]);
  const [selectedAgents, setSelectedAgents] = useState<Set<string>>(new Set());
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [roomName, setRoomName] = useState('');
  const [showAddAgent, setShowAddAgent] = useState(false);
  const [newAgentName, setNewAgentName] = useState('');
  const [newAgentPersonality, setNewAgentPersonality] = useState('');
  const [newAgentColor, setNewAgentColor] = useState('#3B82F6');

  useEffect(() => {
    loadData();
  }, [roomId]);

  async function loadData() {
    try {
      const { data: roomData } = await supabase
        .from('chat_rooms')
        .select('name')
        .eq('id', roomId)
        .maybeSingle();

      if (roomData) {
        setRoomName(roomData.name);
      }

      const { data: agentsData, error: agentsError } = await supabase
        .from('ai_agents')
        .select('*')
        .order('created_at', { ascending: true });

      if (agentsError) throw agentsError;

      const { data: roomAgents } = await supabase
        .from('room_agents')
        .select('agent_id')
        .eq('room_id', roomId);

      const existingAgentIds = new Set((roomAgents || []).map(ra => ra.agent_id));

      setAgents(agentsData as AIAgent[]);
      setSelectedAgents(existingAgentIds);
    } catch (error) {
      console.error('Error loading agents:', error);
    } finally {
      setLoading(false);
    }
  }

  function toggleAgent(agentId: string) {
    setSelectedAgents(prev => {
      const next = new Set(prev);
      if (next.has(agentId)) {
        next.delete(agentId);
      } else {
        next.add(agentId);
      }
      return next;
    });
  }

  async function addAgent() {
    if (!newAgentName.trim() || !newAgentPersonality.trim()) {
      alert('Please provide both name and personality');
      return;
    }

    try {
      const { data, error } = await supabase
        .from('ai_agents')
        .insert({
          name: newAgentName.trim(),
          personality: newAgentPersonality.trim(),
          avatar_color: newAgentColor,
          system_prompt: `You are ${newAgentName.trim()}. ${newAgentPersonality.trim()}`
        })
        .select()
        .single();

      if (error) throw error;

      if (data) {
        setAgents(prev => [...prev, data as AIAgent]);
        setNewAgentName('');
        setNewAgentPersonality('');
        setNewAgentColor('#3B82F6');
        setShowAddAgent(false);
      }
    } catch (error) {
      console.error('Error adding agent:', error);
      alert('Failed to add agent');
    }
  }

  async function handleContinue() {
    if (selectedAgents.size < 2) {
      alert('Please select at least 2 AI agents');
      return;
    }

    setSaving(true);
    try {
      await supabase
        .from('room_agents')
        .delete()
        .eq('room_id', roomId);

      const insertData = Array.from(selectedAgents).map(agentId => ({
        room_id: roomId,
        agent_id: agentId
      }));

      await supabase
        .from('room_agents')
        .insert(insertData);

      onComplete();
    } catch (error) {
      console.error('Error saving agents:', error);
    } finally {
      setSaving(false);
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
    <div className="min-h-screen bg-gradient-to-br from-violet-50 via-fuchsia-50 to-pink-50">
      <div className="max-w-5xl mx-auto px-6 py-12">
        <button
          onClick={onBack}
          className="mb-8 px-4 py-2 bg-white border-4 border-gray-900 rounded-xl font-bold text-gray-900 hover:-translate-x-1 transition-transform shadow-[4px_4px_0px_0px_rgba(0,0,0,1)]"
        >
          ← Back
        </button>

        <div className="mb-10 bg-white rounded-3xl border-4 border-gray-900 p-8 shadow-[8px_8px_0px_0px_rgba(0,0,0,1)]">
          <div className="flex items-center justify-between mb-3">
            <h1 className="text-4xl font-black tracking-tight text-gray-900">
              Choose AI Agents
            </h1>
            <button
              onClick={() => setShowAddAgent(true)}
              className="px-6 py-3 bg-green-400 text-gray-900 border-4 border-gray-900 rounded-xl hover:bg-green-500 transition-all flex items-center gap-2 font-black shadow-[4px_4px_0px_0px_rgba(0,0,0,1)] hover:-translate-y-1"
            >
              <Plus className="w-5 h-5" strokeWidth={3} />
              Add Agent
            </button>
          </div>
          <p className="text-lg text-gray-700 font-semibold">
            Select at least 2 agents for <span className="text-violet-600 font-black">{roomName}</span>
          </p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-6 mb-10">
          {agents.map((agent) => (
            <button
              key={agent.id}
              onClick={() => toggleAgent(agent.id)}
              className={`p-6 border-4 border-gray-900 rounded-3xl transition-all text-left hover:-translate-y-1 ${
                selectedAgents.has(agent.id)
                  ? 'bg-yellow-300 shadow-[8px_8px_0px_0px_rgba(0,0,0,1)]'
                  : 'bg-white hover:shadow-[8px_8px_0px_0px_rgba(0,0,0,1)] shadow-[4px_4px_0px_0px_rgba(0,0,0,1)]'
              }`}
            >
              <div className="flex items-start justify-between mb-4">
                <div
                  className="w-16 h-16 rounded-2xl flex items-center justify-center text-white text-2xl font-black border-4 border-gray-900 shadow-[4px_4px_0px_0px_rgba(0,0,0,1)]"
                  style={{ backgroundColor: agent.avatar_color }}
                >
                  {agent.name[0]}
                </div>
                {selectedAgents.has(agent.id) && (
                  <div className="w-8 h-8 bg-gray-900 rounded-xl flex items-center justify-center shadow-[2px_2px_0px_0px_rgba(0,0,0,0.5)]">
                    <Check className="w-5 h-5 text-yellow-300" strokeWidth={4} />
                  </div>
                )}
              </div>

              <h3 className="text-xl font-black text-gray-900 mb-2">
                {agent.name}
              </h3>
              <p className="text-sm text-gray-700 font-semibold">
                {agent.personality}
              </p>
            </button>
          ))}
        </div>

        <div className="flex justify-between items-center bg-white rounded-3xl border-4 border-gray-900 p-6 shadow-[8px_8px_0px_0px_rgba(0,0,0,1)]">
          <p className="text-lg text-gray-900 font-black">
            {selectedAgents.size} agent{selectedAgents.size !== 1 ? 's' : ''} selected
          </p>
          <button
            onClick={handleContinue}
            disabled={selectedAgents.size < 2 || saving}
            className="px-8 py-4 bg-violet-500 text-white border-4 border-gray-900 rounded-2xl hover:bg-violet-600 disabled:bg-gray-300 disabled:cursor-not-allowed transition-all flex items-center gap-2 font-black text-lg shadow-[4px_4px_0px_0px_rgba(0,0,0,1)] hover:-translate-y-1 hover:shadow-[6px_6px_0px_0px_rgba(0,0,0,1)]"
          >
            {saving ? 'Starting...' : 'Start Conversation'}
            <ArrowRight className="w-6 h-6" strokeWidth={3} />
          </button>
        </div>
      </div>

      {showAddAgent && (
        <div className="fixed inset-0 bg-black/50 flex items-center justify-center p-6 z-50">
          <div className="bg-white rounded-3xl border-4 border-gray-900 shadow-[12px_12px_0px_0px_rgba(0,0,0,1)] max-w-md w-full p-8">
            <div className="flex items-center justify-between mb-6">
              <h2 className="text-3xl font-black text-gray-900">Add New Agent</h2>
              <button
                onClick={() => setShowAddAgent(false)}
                className="w-10 h-10 bg-gray-200 hover:bg-gray-300 border-4 border-gray-900 rounded-xl flex items-center justify-center transition-all shadow-[3px_3px_0px_0px_rgba(0,0,0,1)]"
              >
                <X className="w-5 h-5" strokeWidth={3} />
              </button>
            </div>

            <div className="space-y-4">
              <div>
                <label className="block text-sm font-black text-gray-900 mb-2">
                  Agent Name
                </label>
                <input
                  type="text"
                  value={newAgentName}
                  onChange={(e) => setNewAgentName(e.target.value)}
                  placeholder="e.g., Sarah"
                  className="w-full px-4 py-3 border-4 border-gray-900 rounded-xl font-semibold focus:outline-none focus:ring-4 focus:ring-violet-300"
                />
              </div>

              <div>
                <label className="block text-sm font-black text-gray-900 mb-2">
                  Personality
                </label>
                <textarea
                  value={newAgentPersonality}
                  onChange={(e) => setNewAgentPersonality(e.target.value)}
                  placeholder="e.g., Creative and enthusiastic, loves brainstorming"
                  rows={3}
                  className="w-full px-4 py-3 border-4 border-gray-900 rounded-xl font-semibold focus:outline-none focus:ring-4 focus:ring-violet-300 resize-none"
                />
              </div>

              <div>
                <label className="block text-sm font-black text-gray-900 mb-2">
                  Avatar Color
                </label>
                <div className="flex gap-3">
                  {['#3B82F6', '#8B5CF6', '#EC4899', '#10B981', '#F59E0B', '#EF4444'].map((color) => (
                    <button
                      key={color}
                      onClick={() => setNewAgentColor(color)}
                      className={`w-12 h-12 rounded-xl border-4 border-gray-900 transition-all shadow-[3px_3px_0px_0px_rgba(0,0,0,1)] hover:-translate-y-0.5 ${
                        newAgentColor === color ? 'ring-4 ring-gray-900 ring-offset-2' : ''
                      }`}
                      style={{ backgroundColor: color }}
                    />
                  ))}
                </div>
              </div>

              <div className="flex gap-3 pt-4">
                <button
                  onClick={() => setShowAddAgent(false)}
                  className="flex-1 px-6 py-3 bg-gray-200 text-gray-900 border-4 border-gray-900 rounded-xl hover:bg-gray-300 transition-all font-black shadow-[4px_4px_0px_0px_rgba(0,0,0,1)] hover:-translate-y-0.5"
                >
                  Cancel
                </button>
                <button
                  onClick={addAgent}
                  className="flex-1 px-6 py-3 bg-green-400 text-gray-900 border-4 border-gray-900 rounded-xl hover:bg-green-500 transition-all font-black shadow-[4px_4px_0px_0px_rgba(0,0,0,1)] hover:-translate-y-0.5"
                >
                  Add Agent
                </button>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
