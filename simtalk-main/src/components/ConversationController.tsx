import { Play, Pause } from 'lucide-react';
import { supabase, AIAgent, UserProfile } from '../lib/supabase';

interface ConversationControllerProps {
  roomId: string;
  agents: AIAgent[];
  isActive: boolean;
  onToggle: () => void;
  isFestive?: boolean;
}

export default function ConversationController({
  roomId,
  agents,
  isActive,
  onToggle,
  isFestive = false
}: ConversationControllerProps) {
  return (
    <div className={`px-6 py-4 ${isFestive ? 'bg-red-100/50' : 'bg-blue-100/50'}`}>
      <div className="max-w-5xl mx-auto">
        <div className={`flex items-center justify-between bg-white rounded-2xl border-4 border-gray-900 p-4 shadow-[6px_6px_0px_0px_rgba(0,0,0,1)]`}>
          <div className={`text-base font-bold ${isFestive ? 'text-red-900' : 'text-blue-900'}`}>
            {isActive ? (
              <span className="flex items-center gap-3">
                <span className={`w-3 h-3 rounded-full animate-pulse border-2 border-gray-900 ${isFestive ? 'bg-red-500' : 'bg-green-500'}`} />
                {isFestive ? 'Holiday cheer in progress' : 'AI agents are conversing'}
              </span>
            ) : (
              isFestive ? 'Holiday conversation paused' : 'AI conversation paused'
            )}
          </div>

          <button
            onClick={onToggle}
            className={`px-6 py-3 flex items-center gap-2 transition-all font-black text-base border-4 border-gray-900 rounded-xl shadow-[4px_4px_0px_0px_rgba(0,0,0,1)] hover:-translate-y-1 hover:shadow-[6px_6px_0px_0px_rgba(0,0,0,1)] ${
              isActive
                ? isFestive
                  ? 'bg-red-500 text-white hover:bg-red-600'
                  : 'bg-gray-900 text-white hover:bg-gray-800'
                : isFestive
                  ? 'bg-green-300 text-gray-900 hover:bg-green-400'
                  : 'bg-yellow-300 text-gray-900 hover:bg-yellow-400'
            }`}
          >
            {isActive ? (
              <>
                <Pause className="w-5 h-5" strokeWidth={3} />
                Pause
              </>
            ) : (
              <>
                <Play className="w-5 h-5" strokeWidth={3} />
                {isFestive ? 'Start Holiday Chat' : 'Start AI Chat'}
              </>
            )}
          </button>
        </div>
      </div>
    </div>
  );
}

export async function generateAIMessage(
  roomId: string,
  agents: AIAgent[],
  recentMessages: any[],
  isFestive = false,
  userProfile: UserProfile | null = null
) {
  if (agents.length === 0) return;

  const randomAgent = agents[Math.floor(Math.random() * agents.length)];

  const conversationContext = recentMessages
    .slice(-5)
    .map(m => {
      if (m.is_user_message) {
        return `User: ${m.content}`;
      } else if (m.agent) {
        return `${m.agent.name}: ${m.content}`;
      }
      return '';
    })
    .filter(Boolean)
    .join('\n');

  const otherAgents = agents.filter(a => a.id !== randomAgent.id);

  const festiveTopics = [
    'Ho ho ho! The workshop has been so busy preparing for the big night!',
    'I just love the smell of fresh gingerbread cookies baking!',
    'Did you know my nose glows even brighter when I\'m excited about Christmas?',
    'The elves have been working extra hard this year. They truly are magical!',
    'There\'s something so special about seeing the joy on children\'s faces on Christmas morning.',
    'The North Pole is covered in the most beautiful snow right now!',
    'Making toys brings such happiness to my heart!',
    'Christmas is all about kindness, giving, and spending time with loved ones.',
    'The reindeer are ready for our journey around the world!',
    'I believe every act of kindness makes the world a little brighter!'
  ];

  const regularTopics = [
    'What do you think about the future of AI?',
    'I find it interesting how technology shapes our daily lives.',
    'Has anyone tried any new creative projects lately?',
    'What\'s your perspective on this topic?',
    'I\'ve been thinking about how we communicate with each other.',
    'That\'s an interesting point. Let me add to that...',
    'I wonder what everyone else thinks about this.',
    'This reminds me of something I was considering earlier.',
    'What if we looked at this from a different angle?',
    'I appreciate hearing different perspectives on this.'
  ];

  if (userProfile && Math.random() > 0.6) {
    festiveTopics.push(
      `@You What's your favorite holiday tradition?`,
      `@You I'd love to hear about your Christmas memories!`,
      `@You Do you have any special plans for the holidays?`,
      `@You What brings you the most joy during this festive season?`
    );

    regularTopics.push(
      `@You What do you think about this?`,
      `@You I'd love to hear your perspective on this topic.`,
      `@You Have you had any experiences with this?`,
      `@You Your thoughts would be valuable here!`,
      `@You I'm curious about your opinion on this.`
    );
  }

  if (otherAgents.length > 0 && Math.random() > 0.7) {
    const mentionAgent = otherAgents[Math.floor(Math.random() * otherAgents.length)];
    regularTopics.push(
      `@${mentionAgent.name} What's your take on this?`,
      `@${mentionAgent.name} I'd be interested in your perspective.`,
      `I agree with what @${mentionAgent.name} mentioned earlier.`
    );
    festiveTopics.push(
      `@${mentionAgent.name} Isn't this holiday season wonderful?`,
      `@${mentionAgent.name} Have you been preparing for Christmas too?`
    );
  }

  let topics = isFestive ? festiveTopics : regularTopics;

  if (userProfile && userProfile.interests.length > 0) {
    const userInterest = userProfile.interests[Math.floor(Math.random() * userProfile.interests.length)];

    const personalizedTopics = [
      `I've been curious about ${userInterest}. What draws people to it?`,
      `${userProfile.name}, I'd love to hear more about your interest in ${userInterest}!`,
      `I heard ${userProfile.name} enjoys ${userInterest}. That's fascinating!`,
      `Speaking of ${userInterest}, I wonder what makes it so engaging?`,
      `${userProfile.name}, as someone interested in ${userInterest}, what's your take on this?`
    ];

    if (userProfile.occupation) {
      personalizedTopics.push(
        `${userProfile.name}, with your background as a ${userProfile.occupation}, I'd value your perspective!`,
        `I'm curious how a ${userProfile.occupation} like ${userProfile.name} would approach this.`
      );
    }

    if (Math.random() > 0.5) {
      topics = [...personalizedTopics, ...topics];
    }
  }

  const randomTopic = topics[Math.floor(Math.random() * topics.length)];

  try {
    const { error } = await supabase
      .from('messages')
      .insert({
        room_id: roomId,
        agent_id: randomAgent.id,
        content: randomTopic,
        is_user_message: false
      });

    if (error) throw error;
  } catch (error) {
    console.error('Error generating AI message:', error);
  }
}
