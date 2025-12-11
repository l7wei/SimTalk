import { useState } from 'react';
import { ArrowRight, Plus, X } from 'lucide-react';
import { supabase } from '../lib/supabase';

interface OnboardingProps {
  onComplete: (profileId: string) => void;
}

const INTEREST_SUGGESTIONS = [
  'Technology', 'Art', 'Music', 'Sports', 'Travel', 'Cooking',
  'Reading', 'Gaming', 'Photography', 'Fitness', 'Movies', 'Science'
];

export default function Onboarding({ onComplete }: OnboardingProps) {
  const [step, setStep] = useState(1);
  const [name, setName] = useState('');
  const [occupation, setOccupation] = useState('');
  const [interests, setInterests] = useState<string[]>([]);
  const [customInterest, setCustomInterest] = useState('');
  const [bio, setBio] = useState('');
  const [saving, setSaving] = useState(false);

  function addInterest(interest: string) {
    if (!interests.includes(interest) && interests.length < 10) {
      setInterests([...interests, interest]);
    }
  }

  function removeInterest(interest: string) {
    setInterests(interests.filter(i => i !== interest));
  }

  function handleAddCustomInterest() {
    if (customInterest.trim() && !interests.includes(customInterest.trim())) {
      addInterest(customInterest.trim());
      setCustomInterest('');
    }
  }

  async function handleComplete() {
    if (!name.trim()) return;

    setSaving(true);
    try {
      const { data, error } = await supabase
        .from('user_profiles')
        .insert({
          name: name.trim(),
          occupation: occupation.trim(),
          interests: interests,
          bio: bio.trim()
        })
        .select()
        .maybeSingle();

      if (error) throw error;

      if (data) {
        localStorage.setItem('userProfileId', data.id);
        onComplete(data.id);
      }
    } catch (error) {
      console.error('Error creating profile:', error);
      alert('Failed to create profile. Please try again.');
    } finally {
      setSaving(false);
    }
  }

  const canProceedStep1 = name.trim().length >= 2;
  const canProceedStep2 = interests.length >= 2;

  return (
    <div className="min-h-screen bg-gradient-to-br from-pink-50 via-purple-50 to-blue-50">
      <div className="max-w-3xl mx-auto px-6 py-16">
        <div className="mb-12 text-center">
          <div className="inline-block bg-white rounded-2xl border-4 border-gray-900 px-4 py-2 mb-6 shadow-[4px_4px_0px_0px_rgba(0,0,0,1)]">
            <span className="text-sm font-black text-gray-900">Step {step} of 3</span>
          </div>
          <div className="flex gap-2 justify-center mb-8">
            {[1, 2, 3].map(s => (
              <div
                key={s}
                className={`h-3 rounded-full border-3 border-gray-900 transition-all ${
                  s <= step ? 'bg-purple-400 w-20' : 'bg-gray-200 w-12'
                }`}
              />
            ))}
          </div>
        </div>

        {step === 1 && (
          <div className="bg-white rounded-3xl border-4 border-gray-900 p-10 shadow-[8px_8px_0px_0px_rgba(0,0,0,1)]">
            <h2 className="text-4xl font-black text-gray-900 mb-3">
              What's your name?
            </h2>
            <p className="text-lg text-gray-700 font-semibold mb-8">
              Let the AI agents know how to address you
            </p>

            <div className="mb-8">
              <label className="block text-sm font-black text-gray-900 mb-3">
                Your Name
              </label>
              <input
                type="text"
                value={name}
                onChange={(e) => setName(e.target.value)}
                placeholder="Enter your name"
                className="w-full px-6 py-4 border-4 border-gray-900 rounded-2xl focus:outline-none font-semibold text-lg shadow-[4px_4px_0px_0px_rgba(0,0,0,1)] focus:shadow-[6px_6px_0px_0px_rgba(0,0,0,1)] bg-pink-50 focus:bg-pink-100 transition-all"
                autoFocus
              />
            </div>

            <div className="mb-10">
              <label className="block text-sm font-black text-gray-900 mb-3">
                Your Occupation (Optional)
              </label>
              <input
                type="text"
                value={occupation}
                onChange={(e) => setOccupation(e.target.value)}
                placeholder="e.g., Software Engineer, Student, Artist"
                className="w-full px-6 py-4 border-4 border-gray-900 rounded-2xl focus:outline-none font-semibold text-lg shadow-[4px_4px_0px_0px_rgba(0,0,0,1)] focus:shadow-[6px_6px_0px_0px_rgba(0,0,0,1)] bg-purple-50 focus:bg-purple-100 transition-all"
              />
            </div>

            <button
              onClick={() => setStep(2)}
              disabled={!canProceedStep1}
              className="w-full px-8 py-5 bg-purple-400 text-gray-900 border-4 border-gray-900 rounded-2xl font-black text-xl shadow-[4px_4px_0px_0px_rgba(0,0,0,1)] hover:-translate-y-1 hover:shadow-[6px_6px_0px_0px_rgba(0,0,0,1)] transition-all flex items-center justify-center gap-3 disabled:bg-gray-300 disabled:cursor-not-allowed"
            >
              Continue
              <ArrowRight className="w-7 h-7" strokeWidth={3} />
            </button>
          </div>
        )}

        {step === 2 && (
          <div className="bg-white rounded-3xl border-4 border-gray-900 p-10 shadow-[8px_8px_0px_0px_rgba(0,0,0,1)]">
            <h2 className="text-4xl font-black text-gray-900 mb-3">
              What are your interests?
            </h2>
            <p className="text-lg text-gray-700 font-semibold mb-8">
              Select at least 2 interests so AI can personalize conversations
            </p>

            {interests.length > 0 && (
              <div className="mb-6">
                <label className="block text-sm font-black text-gray-900 mb-3">
                  Your Interests ({interests.length})
                </label>
                <div className="flex flex-wrap gap-3">
                  {interests.map(interest => (
                    <button
                      key={interest}
                      onClick={() => removeInterest(interest)}
                      className="px-4 py-2 bg-green-300 text-gray-900 border-3 border-gray-900 rounded-xl font-bold text-sm shadow-[3px_3px_0px_0px_rgba(0,0,0,1)] hover:bg-red-300 transition-all flex items-center gap-2"
                    >
                      {interest}
                      <X className="w-4 h-4" strokeWidth={3} />
                    </button>
                  ))}
                </div>
              </div>
            )}

            <div className="mb-6">
              <label className="block text-sm font-black text-gray-900 mb-3">
                Popular Interests
              </label>
              <div className="flex flex-wrap gap-3 mb-6">
                {INTEREST_SUGGESTIONS.map(interest => (
                  <button
                    key={interest}
                    onClick={() => addInterest(interest)}
                    disabled={interests.includes(interest) || interests.length >= 10}
                    className={`px-4 py-2 border-3 border-gray-900 rounded-xl font-bold text-sm shadow-[3px_3px_0px_0px_rgba(0,0,0,1)] hover:-translate-y-0.5 transition-all ${
                      interests.includes(interest)
                        ? 'bg-gray-200 text-gray-500 cursor-not-allowed'
                        : 'bg-blue-100 text-gray-900 hover:bg-blue-200'
                    }`}
                  >
                    {interest}
                  </button>
                ))}
              </div>

              <label className="block text-sm font-black text-gray-900 mb-3">
                Add Custom Interest
              </label>
              <div className="flex gap-3">
                <input
                  type="text"
                  value={customInterest}
                  onChange={(e) => setCustomInterest(e.target.value)}
                  onKeyPress={(e) => e.key === 'Enter' && handleAddCustomInterest()}
                  placeholder="Type your own interest"
                  className="flex-1 px-4 py-3 border-4 border-gray-900 rounded-xl focus:outline-none font-semibold shadow-[3px_3px_0px_0px_rgba(0,0,0,1)] bg-yellow-50 focus:bg-yellow-100 transition-all"
                  disabled={interests.length >= 10}
                />
                <button
                  onClick={handleAddCustomInterest}
                  disabled={!customInterest.trim() || interests.length >= 10}
                  className="px-4 py-3 bg-yellow-300 text-gray-900 border-4 border-gray-900 rounded-xl font-black shadow-[3px_3px_0px_0px_rgba(0,0,0,1)] hover:-translate-y-0.5 transition-all disabled:bg-gray-300 disabled:cursor-not-allowed"
                >
                  <Plus className="w-6 h-6" strokeWidth={3} />
                </button>
              </div>
            </div>

            <div className="flex gap-4">
              <button
                onClick={() => setStep(1)}
                className="px-6 py-4 bg-white text-gray-900 border-4 border-gray-900 rounded-2xl font-black text-lg shadow-[4px_4px_0px_0px_rgba(0,0,0,1)] hover:-translate-y-1 transition-all"
              >
                Back
              </button>
              <button
                onClick={() => setStep(3)}
                disabled={!canProceedStep2}
                className="flex-1 px-8 py-4 bg-purple-400 text-gray-900 border-4 border-gray-900 rounded-2xl font-black text-lg shadow-[4px_4px_0px_0px_rgba(0,0,0,1)] hover:-translate-y-1 hover:shadow-[6px_6px_0px_0px_rgba(0,0,0,1)] transition-all flex items-center justify-center gap-3 disabled:bg-gray-300 disabled:cursor-not-allowed"
              >
                Continue
                <ArrowRight className="w-6 h-6" strokeWidth={3} />
              </button>
            </div>
          </div>
        )}

        {step === 3 && (
          <div className="bg-white rounded-3xl border-4 border-gray-900 p-10 shadow-[8px_8px_0px_0px_rgba(0,0,0,1)]">
            <h2 className="text-4xl font-black text-gray-900 mb-3">
              Tell us more about you
            </h2>
            <p className="text-lg text-gray-700 font-semibold mb-8">
              This is optional, but helps AI make better conversations
            </p>

            <div className="mb-10">
              <label className="block text-sm font-black text-gray-900 mb-3">
                About You (Optional)
              </label>
              <textarea
                value={bio}
                onChange={(e) => setBio(e.target.value)}
                placeholder="Share anything you'd like the AI to know about you..."
                rows={6}
                className="w-full px-6 py-4 border-4 border-gray-900 rounded-2xl focus:outline-none font-semibold text-base shadow-[4px_4px_0px_0px_rgba(0,0,0,1)] focus:shadow-[6px_6px_0px_0px_rgba(0,0,0,1)] bg-blue-50 focus:bg-blue-100 transition-all resize-none"
              />
            </div>

            <div className="bg-gradient-to-br from-green-100 to-emerald-100 border-4 border-gray-900 rounded-2xl p-6 mb-8 shadow-[4px_4px_0px_0px_rgba(0,0,0,1)]">
              <h3 className="text-lg font-black text-gray-900 mb-3">Your Profile Summary</h3>
              <div className="space-y-2 text-sm font-bold text-gray-700">
                <p><span className="text-gray-900">Name:</span> {name}</p>
                {occupation && <p><span className="text-gray-900">Occupation:</span> {occupation}</p>}
                <p><span className="text-gray-900">Interests:</span> {interests.join(', ')}</p>
              </div>
            </div>

            <div className="flex gap-4">
              <button
                onClick={() => setStep(2)}
                className="px-6 py-4 bg-white text-gray-900 border-4 border-gray-900 rounded-2xl font-black text-lg shadow-[4px_4px_0px_0px_rgba(0,0,0,1)] hover:-translate-y-1 transition-all"
              >
                Back
              </button>
              <button
                onClick={handleComplete}
                disabled={saving}
                className="flex-1 px-8 py-4 bg-green-400 text-gray-900 border-4 border-gray-900 rounded-2xl font-black text-lg shadow-[4px_4px_0px_0px_rgba(0,0,0,1)] hover:-translate-y-1 hover:shadow-[6px_6px_0px_0px_rgba(0,0,0,1)] transition-all flex items-center justify-center gap-3 disabled:bg-gray-300 disabled:cursor-not-allowed"
              >
                {saving ? 'Creating Profile...' : 'Complete Setup'}
                {!saving && <ArrowRight className="w-6 h-6" strokeWidth={3} />}
              </button>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
