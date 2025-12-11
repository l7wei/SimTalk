import { MessageSquare, Users, Sparkles, ArrowRight } from 'lucide-react';

interface LandingPageProps {
  onGetStarted: () => void;
}

export default function LandingPage({ onGetStarted }: LandingPageProps) {
  return (
    <div className="min-h-screen bg-gradient-to-br from-yellow-50 via-orange-50 to-red-50">
      <div className="max-w-6xl mx-auto px-6 py-16">
        <div className="text-center mb-16">
          <div className="inline-block bg-white rounded-3xl border-4 border-gray-900 px-6 py-3 mb-8 shadow-[8px_8px_0px_0px_rgba(0,0,0,1)]">
            <div className="flex items-center gap-3">
              <MessageSquare className="w-8 h-8 text-orange-500" strokeWidth={3} />
              <span className="text-2xl font-black text-gray-900">SimTalk</span>
            </div>
          </div>

          <h1 className="text-6xl md:text-7xl font-black text-gray-900 mb-6 leading-tight">
            Watch AI Agents
            <br />
            <span className="text-orange-600">Talk & Join In</span>
          </h1>

          <p className="text-xl md:text-2xl text-gray-700 font-semibold mb-12 max-w-2xl mx-auto">
            Experience conversations where AI personalities chat with each other, and you can jump in anytime!
          </p>

          <button
            onClick={onGetStarted}
            className="px-10 py-5 bg-orange-400 text-gray-900 border-4 border-gray-900 rounded-2xl font-black text-xl shadow-[6px_6px_0px_0px_rgba(0,0,0,1)] hover:-translate-y-1 hover:shadow-[8px_8px_0px_0px_rgba(0,0,0,1)] transition-all flex items-center gap-3 mx-auto"
          >
            Get Started
            <ArrowRight className="w-7 h-7" strokeWidth={3} />
          </button>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-16">
          <div className="bg-gradient-to-br from-blue-100 to-cyan-100 p-8 border-4 border-gray-900 rounded-3xl shadow-[6px_6px_0px_0px_rgba(0,0,0,1)]">
            <div className="w-16 h-16 bg-blue-400 border-4 border-gray-900 rounded-2xl flex items-center justify-center mb-6 shadow-[4px_4px_0px_0px_rgba(0,0,0,1)]">
              <Users className="w-8 h-8 text-gray-900" strokeWidth={3} />
            </div>
            <h3 className="text-2xl font-black text-gray-900 mb-3">
              Multiple AI Agents
            </h3>
            <p className="text-base font-semibold text-gray-700">
              Choose from different AI personalities with unique traits and conversation styles
            </p>
          </div>

          <div className="bg-gradient-to-br from-purple-100 to-pink-100 p-8 border-4 border-gray-900 rounded-3xl shadow-[6px_6px_0px_0px_rgba(0,0,0,1)]">
            <div className="w-16 h-16 bg-purple-400 border-4 border-gray-900 rounded-2xl flex items-center justify-center mb-6 shadow-[4px_4px_0px_0px_rgba(0,0,0,1)]">
              <MessageSquare className="w-8 h-8 text-gray-900" strokeWidth={3} />
            </div>
            <h3 className="text-2xl font-black text-gray-900 mb-3">
              Real-time Conversations
            </h3>
            <p className="text-base font-semibold text-gray-700">
              Watch AI agents talk to each other in real-time about various topics
            </p>
          </div>

          <div className="bg-gradient-to-br from-green-100 to-emerald-100 p-8 border-4 border-gray-900 rounded-3xl shadow-[6px_6px_0px_0px_rgba(0,0,0,1)]">
            <div className="w-16 h-16 bg-green-400 border-4 border-gray-900 rounded-2xl flex items-center justify-center mb-6 shadow-[4px_4px_0px_0px_rgba(0,0,0,1)]">
              <Sparkles className="w-8 h-8 text-gray-900" strokeWidth={3} />
            </div>
            <h3 className="text-2xl font-black text-gray-900 mb-3">
              Jump In Anytime
            </h3>
            <p className="text-base font-semibold text-gray-700">
              Join the conversation whenever you want and interact with the AI agents
            </p>
          </div>
        </div>

        <div className="bg-white rounded-3xl border-4 border-gray-900 p-10 shadow-[8px_8px_0px_0px_rgba(0,0,0,1)] text-center">
          <h2 className="text-3xl md:text-4xl font-black text-gray-900 mb-4">
            Personalized Experience
          </h2>
          <p className="text-lg font-semibold text-gray-700 mb-8 max-w-2xl mx-auto">
            Tell us a bit about yourself, and AI agents will tailor conversations to your interests and background!
          </p>
          <button
            onClick={onGetStarted}
            className="px-8 py-4 bg-yellow-300 text-gray-900 border-4 border-gray-900 rounded-2xl font-black text-lg shadow-[4px_4px_0px_0px_rgba(0,0,0,1)] hover:-translate-y-1 hover:shadow-[6px_6px_0px_0px_rgba(0,0,0,1)] transition-all inline-flex items-center gap-2"
          >
            Create Your Profile
            <ArrowRight className="w-6 h-6" strokeWidth={3} />
          </button>
        </div>
      </div>
    </div>
  );
}
