import { useEffect, useState, useRef } from 'react';
import { ArrowLeft, Send, Users, Loader2, Snowflake } from 'lucide-react';
import { supabase, ChatRoom as ChatRoomType, Message, AIAgent, RoomAgent, UserProfile } from '../lib/supabase';
import ConversationController, { generateAIMessage } from './ConversationController';

interface ChatRoomProps {
  roomId: string;
  onBack: () => void;
  userProfileId: string | null;
}

export default function ChatRoom({ roomId, onBack, userProfileId }: ChatRoomProps) {
  const [room, setRoom] = useState<ChatRoomType | null>(null);
  const [messages, setMessages] = useState<Message[]>([]);
  const [agents, setAgents] = useState<AIAgent[]>([]);
  const [userProfile, setUserProfile] = useState<UserProfile | null>(null);
  const [inputValue, setInputValue] = useState('');
  const [loading, setLoading] = useState(true);
  const [sending, setSending] = useState(false);
  const [isConversationActive, setIsConversationActive] = useState(false);
  const [showMentionDropdown, setShowMentionDropdown] = useState(false);
  const [mentionSearchTerm, setMentionSearchTerm] = useState('');
  const [mentionStartPos, setMentionStartPos] = useState(0);
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const conversationIntervalRef = useRef<NodeJS.Timeout | null>(null);
  const inputRef = useRef<HTMLInputElement>(null);

  useEffect(() => {
    loadRoomData();
    subscribeToMessages();

    return () => {
      supabase.channel(`room:${roomId}`).unsubscribe();
      if (conversationIntervalRef.current) {
        clearInterval(conversationIntervalRef.current);
      }
    };
  }, [roomId]);

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  async function loadRoomData() {
    try {
      const { data: roomData, error: roomError } = await supabase
        .from('chat_rooms')
        .select('*')
        .eq('id', roomId)
        .maybeSingle();

      if (roomError) throw roomError;

      const { data: roomAgents, error: agentsError } = await supabase
        .from('room_agents')
        .select('*, agent:ai_agents(*)')
        .eq('room_id', roomId);

      if (agentsError) throw agentsError;

      const agentsData = (roomAgents as any[]).map(ra => ra.agent);

      const { data: messagesData, error: messagesError } = await supabase
        .from('messages')
        .select('*, agent:ai_agents(*)')
        .eq('room_id', roomId)
        .order('created_at', { ascending: true });

      if (messagesError) throw messagesError;

      if (userProfileId) {
        const { data: profileData, error: profileError } = await supabase
          .from('user_profiles')
          .select('*')
          .eq('id', userProfileId)
          .maybeSingle();

        if (!profileError && profileData) {
          setUserProfile(profileData as UserProfile);
        }
      }

      setRoom(roomData as ChatRoomType);
      setAgents(agentsData);
      setMessages(messagesData as Message[]);
    } catch (error) {
      console.error('Error loading room data:', error);
    } finally {
      setLoading(false);
    }
  }

  function subscribeToMessages() {
    const channel = supabase
      .channel(`room:${roomId}`)
      .on(
        'postgres_changes',
        {
          event: 'INSERT',
          schema: 'public',
          table: 'messages',
          filter: `room_id=eq.${roomId}`
        },
        async (payload) => {
          const newMessage = payload.new as Message;

          if (newMessage.agent_id) {
            const { data: agentData } = await supabase
              .from('ai_agents')
              .select('*')
              .eq('id', newMessage.agent_id)
              .maybeSingle();

            newMessage.agent = agentData as AIAgent;
          }

          setMessages(prev => [...prev, newMessage]);
        }
      )
      .subscribe();

    return channel;
  }

  function handleInputChange(e: React.ChangeEvent<HTMLInputElement>) {
    const value = e.target.value;
    const cursorPos = e.target.selectionStart || 0;

    setInputValue(value);

    const textBeforeCursor = value.slice(0, cursorPos);
    const lastAtIndex = textBeforeCursor.lastIndexOf('@');

    if (lastAtIndex !== -1 && lastAtIndex === textBeforeCursor.length - 1) {
      setShowMentionDropdown(true);
      setMentionStartPos(lastAtIndex);
      setMentionSearchTerm('');
    } else if (lastAtIndex !== -1) {
      const textAfterAt = textBeforeCursor.slice(lastAtIndex + 1);
      const hasSpace = textAfterAt.includes(' ');

      if (!hasSpace) {
        setShowMentionDropdown(true);
        setMentionStartPos(lastAtIndex);
        setMentionSearchTerm(textAfterAt);
      } else {
        setShowMentionDropdown(false);
      }
    } else {
      setShowMentionDropdown(false);
    }
  }

  function insertMention(name: string) {
    const beforeMention = inputValue.slice(0, mentionStartPos);
    const afterMention = inputValue.slice(inputRef.current?.selectionStart || inputValue.length);
    const newValue = `${beforeMention}@${name} ${afterMention}`;

    setInputValue(newValue);
    setShowMentionDropdown(false);
    inputRef.current?.focus();
  }

  function getMentionSuggestions() {
    const suggestions = [
      ...agents.map(agent => ({ type: 'agent' as const, name: agent.name, color: agent.avatar_color })),
    ];

    if (userProfile) {
      suggestions.unshift({ type: 'user' as const, name: 'You', color: '#fbbf24' });
    }

    if (!mentionSearchTerm) return suggestions;

    return suggestions.filter(s =>
      s.name.toLowerCase().includes(mentionSearchTerm.toLowerCase())
    );
  }

  async function handleSendMessage(e: React.FormEvent) {
    e.preventDefault();
    if (!inputValue.trim() || sending) return;

    setSending(true);
    try {
      await supabase
        .from('messages')
        .insert({
          room_id: roomId,
          content: inputValue.trim(),
          is_user_message: true
        });

      setInputValue('');
      setShowMentionDropdown(false);
    } catch (error) {
      console.error('Error sending message:', error);
    } finally {
      setSending(false);
    }
  }

  function scrollToBottom() {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }

  function renderMessageContent(content: string, isFestive: boolean) {
    const mentionRegex = /@(\w+)/g;
    const parts = [];
    let lastIndex = 0;
    let match;

    while ((match = mentionRegex.exec(content)) !== null) {
      if (match.index > lastIndex) {
        parts.push(content.slice(lastIndex, match.index));
      }

      const mentionName = match[1];
      const isUserMention = mentionName === 'You' || (userProfile && mentionName === userProfile.display_name);
      const agent = agents.find(a => a.name === mentionName);

      parts.push(
        <span
          key={match.index}
          className={`font-black px-2 py-0.5 rounded ${
            isUserMention
              ? 'bg-yellow-400 text-gray-900'
              : isFestive
                ? 'bg-green-400 text-gray-900'
                : 'bg-blue-400 text-gray-900'
          }`}
        >
          @{mentionName}
        </span>
      );

      lastIndex = match.index + match[0].length;
    }

    if (lastIndex < content.length) {
      parts.push(content.slice(lastIndex));
    }

    return parts.length > 0 ? parts : content;
  }

  function toggleConversation() {
    if (isConversationActive) {
      if (conversationIntervalRef.current) {
        clearInterval(conversationIntervalRef.current);
        conversationIntervalRef.current = null;
      }
      setIsConversationActive(false);

      supabase
        .from('chat_rooms')
        .update({ is_active: false })
        .eq('id', roomId)
        .then();
    } else {
      setIsConversationActive(true);

      supabase
        .from('chat_rooms')
        .update({ is_active: true })
        .eq('id', roomId)
        .then();

      if (room) {
        generateAIMessage(roomId, agents, messages, room.room_type === 'festive', userProfile);

        conversationIntervalRef.current = setInterval(() => {
          generateAIMessage(roomId, agents, messages, room.room_type === 'festive', userProfile);
        }, 8000);
      }
    }
  }

  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-screen bg-white">
        <div className="text-gray-400">Loading...</div>
      </div>
    );
  }

  if (!room) {
    return (
      <div className="flex items-center justify-center min-h-screen bg-white">
        <div className="text-gray-400">Room not found</div>
      </div>
    );
  }

  const isFestive = room.room_type === 'festive';

  return (
    <div className={`flex flex-col h-screen relative ${isFestive ? 'bg-gradient-to-br from-red-100 via-yellow-50 to-green-100' : 'bg-gradient-to-br from-cyan-50 via-blue-50 to-indigo-50'}`}>
      {isFestive && (
        <>
          <div className="absolute top-4 left-8 text-red-400 opacity-30 animate-pulse">
            <Snowflake className="w-12 h-12" />
          </div>
          <div className="absolute top-20 right-12 text-green-400 opacity-25 animate-pulse" style={{ animationDelay: '1s' }}>
            <Snowflake className="w-10 h-10" />
          </div>
          <div className="absolute top-32 left-1/4 text-red-300 opacity-20 animate-pulse" style={{ animationDelay: '2s' }}>
            <Snowflake className="w-8 h-8" />
          </div>
          <div className="absolute top-48 right-1/3 text-green-300 opacity-30 animate-pulse" style={{ animationDelay: '0.5s' }}>
            <Snowflake className="w-10 h-10" />
          </div>
        </>
      )}

      <div className={`border-b-4 border-gray-900 ${isFestive ? 'bg-white' : 'bg-white'} px-6 py-6 relative z-10 shadow-[0px_4px_0px_0px_rgba(0,0,0,1)]`}>
        <div className="max-w-5xl mx-auto">
          <div className="flex items-center justify-between mb-4">
            <div className="flex items-center gap-4">
              <button
                onClick={onBack}
                className={`p-3 border-3 border-gray-900 rounded-xl transition-all hover:-translate-x-1 shadow-[3px_3px_0px_0px_rgba(0,0,0,1)] ${isFestive ? 'bg-red-400' : 'bg-blue-400'}`}
              >
                <ArrowLeft className={`w-6 h-6 text-gray-900`} strokeWidth={3} />
              </button>
              <div>
                <div className="flex items-center gap-3">
                  <h1 className={`text-2xl font-black ${isFestive ? 'text-red-900' : 'text-blue-900'}`}>
                    {room.name}
                  </h1>
                  {isFestive && (
                    <Snowflake className="w-6 h-6 text-red-600" strokeWidth={3} />
                  )}
                </div>
                <p className={`text-sm font-bold ${isFestive ? 'text-red-700' : 'text-blue-700'}`}>
                  {room.description}
                </p>
              </div>
            </div>

            <div className={`flex items-center gap-3 px-4 py-2 border-3 border-gray-900 rounded-xl shadow-[3px_3px_0px_0px_rgba(0,0,0,1)] ${isFestive ? 'bg-green-400' : 'bg-purple-400'}`}>
              <Users className={`w-5 h-5 text-gray-900`} strokeWidth={3} />
              <span className={`text-lg font-black text-gray-900`}>{agents.length}</span>
            </div>
          </div>

          <div className="flex flex-wrap gap-2 items-center">
            {agents.map(agent => (
              <div
                key={agent.id}
                className="flex items-center gap-2 px-3 py-2 bg-white border-3 border-gray-900 rounded-xl shadow-[2px_2px_0px_0px_rgba(0,0,0,1)]"
              >
                <div
                  className="w-6 h-6 rounded-full border-2 border-gray-900"
                  style={{ backgroundColor: agent.avatar_color }}
                />
                <span className="text-sm font-bold text-gray-900">
                  {agent.name}
                </span>
              </div>
            ))}
          </div>
        </div>
      </div>

      <div className="flex-1 overflow-y-auto px-6 py-8">
        <div className="max-w-5xl mx-auto space-y-6">
          {messages.length === 0 ? (
            <div className="text-center py-12">
              <div className="inline-block bg-white border-4 border-gray-900 rounded-3xl px-8 py-6 shadow-[8px_8px_0px_0px_rgba(0,0,0,1)]">
                <p className="font-black text-lg text-gray-700">No messages yet. AI agents will start talking soon...</p>
              </div>
            </div>
          ) : (
            messages.map((message) => (
              <div
                key={message.id}
                className={`flex gap-4 ${message.is_user_message ? 'justify-end' : ''}`}
              >
                {!message.is_user_message && message.agent && (
                  <div
                    className="w-14 h-14 rounded-2xl flex-shrink-0 flex items-center justify-center text-white text-xl font-black border-4 border-gray-900 shadow-[4px_4px_0px_0px_rgba(0,0,0,1)]"
                    style={{ backgroundColor: message.agent.avatar_color }}
                  >
                    {message.agent.name[0]}
                  </div>
                )}

                <div className={`flex-1 max-w-2xl ${message.is_user_message ? 'text-right' : ''}`}>
                  {!message.is_user_message && message.agent && (
                    <div className={`text-base font-black mb-2 ${isFestive ? 'text-red-900' : 'text-blue-900'}`}>
                      {message.agent.name}
                    </div>
                  )}
                  <div
                    className={`inline-block px-6 py-4 border-4 border-gray-900 rounded-2xl shadow-[4px_4px_0px_0px_rgba(0,0,0,1)] ${
                      message.is_user_message
                        ? isFestive ? 'bg-green-400 text-gray-900' : 'bg-gray-900 text-white'
                        : isFestive ? 'bg-red-200 text-red-900' : 'bg-white text-gray-900'
                    }`}
                  >
                    <p className="font-semibold text-base">{renderMessageContent(message.content, isFestive)}</p>
                  </div>
                  <div className={`text-sm mt-2 font-bold ${isFestive ? 'text-red-600' : 'text-blue-600'}`}>
                    {new Date(message.created_at).toLocaleTimeString()}
                  </div>
                </div>

                {message.is_user_message && (
                  <div className={`w-14 h-14 rounded-2xl flex-shrink-0 flex items-center justify-center text-gray-900 text-xs font-black border-4 border-gray-900 shadow-[4px_4px_0px_0px_rgba(0,0,0,1)] ${isFestive ? 'bg-green-400' : 'bg-yellow-300'}`}>
                    You
                  </div>
                )}
              </div>
            ))
          )}
          <div ref={messagesEndRef} />
        </div>
      </div>

      <ConversationController
        roomId={roomId}
        agents={agents}
        isActive={isConversationActive}
        onToggle={toggleConversation}
        isFestive={isFestive}
      />

      <div className={`border-t-4 border-gray-900 px-6 py-6 bg-white shadow-[0px_-4px_0px_0px_rgba(0,0,0,1)]`}>
        <form onSubmit={handleSendMessage} className="max-w-5xl mx-auto relative">
          {showMentionDropdown && getMentionSuggestions().length > 0 && (
            <div className="absolute bottom-full mb-2 left-0 bg-white border-4 border-gray-900 rounded-2xl shadow-[6px_6px_0px_0px_rgba(0,0,0,1)] p-2 min-w-[250px] max-h-[300px] overflow-y-auto z-50">
              {getMentionSuggestions().map((suggestion, index) => (
                <button
                  key={index}
                  type="button"
                  onClick={() => insertMention(suggestion.name)}
                  className="w-full flex items-center gap-3 px-4 py-3 hover:bg-gray-100 rounded-xl transition-colors text-left"
                >
                  <div
                    className="w-8 h-8 rounded-full border-3 border-gray-900 flex items-center justify-center text-xs font-black text-white"
                    style={{ backgroundColor: suggestion.color }}
                  >
                    {suggestion.name[0]}
                  </div>
                  <span className="text-base font-bold text-gray-900">
                    {suggestion.name}
                  </span>
                  <span className="text-sm font-semibold text-gray-500 ml-auto">
                    {suggestion.type === 'agent' ? 'Agent' : 'User'}
                  </span>
                </button>
              ))}
            </div>
          )}

          <div className="flex gap-4">
            <input
              ref={inputRef}
              type="text"
              value={inputValue}
              onChange={handleInputChange}
              placeholder={isFestive ? "Join the holiday conversation... (Type @ to mention)" : "Join the conversation... (Type @ to mention)"}
              className={`flex-1 px-6 py-4 border-4 border-gray-900 rounded-2xl focus:outline-none transition-all font-semibold text-base shadow-[4px_4px_0px_0px_rgba(0,0,0,1)] focus:shadow-[6px_6px_0px_0px_rgba(0,0,0,1)] ${
                isFestive
                  ? 'bg-red-100 focus:bg-red-200'
                  : 'bg-blue-100 focus:bg-blue-200'
              }`}
              disabled={sending}
            />
            <button
              type="submit"
              disabled={!inputValue.trim() || sending}
              className={`px-8 py-4 text-gray-900 disabled:bg-gray-300 disabled:cursor-not-allowed transition-all flex items-center gap-3 border-4 border-gray-900 rounded-2xl font-black shadow-[4px_4px_0px_0px_rgba(0,0,0,1)] hover:-translate-y-1 hover:shadow-[6px_6px_0px_0px_rgba(0,0,0,1)] ${
                isFestive
                  ? 'bg-green-400 hover:bg-green-500'
                  : 'bg-yellow-300 hover:bg-yellow-400'
              }`}
            >
              {sending ? (
                <Loader2 className="w-6 h-6 animate-spin" strokeWidth={3} />
              ) : (
                <Send className="w-6 h-6" strokeWidth={3} />
              )}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}
