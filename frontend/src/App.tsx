import { useState, useEffect } from 'react';
import LandingPage from './components/LandingPage';
import Onboarding from './components/Onboarding';
import RoomList from './components/RoomList';
import AgentSetup from './components/AgentSetup';
import ChatRoom from './components/ChatRoom';

type View = 'landing' | 'onboarding' | 'rooms' | 'setup' | 'chat';

function App() {
  const [currentView, setCurrentView] = useState<View>('landing');
  const [selectedRoomId, setSelectedRoomId] = useState<string | null>(null);
  const [userProfileId, setUserProfileId] = useState<string | null>(null);

  useEffect(() => {
    const savedProfileId = localStorage.getItem('userProfileId');
    if (savedProfileId) {
      setUserProfileId(savedProfileId);
      setCurrentView('rooms');
    }
  }, []);

  function handleGetStarted() {
    setCurrentView('onboarding');
  }

  function handleOnboardingComplete(profileId: string) {
    setUserProfileId(profileId);
    setCurrentView('rooms');
  }

  function handleSelectRoom(roomId: string) {
    setSelectedRoomId(roomId);
    setCurrentView('setup');
  }

  function handleSetupComplete() {
    setCurrentView('chat');
  }

  function handleBackToRooms() {
    setCurrentView('rooms');
    setSelectedRoomId(null);
  }

  function handleBackToSetup() {
    setCurrentView('setup');
  }

  return (
    <>
      {currentView === 'landing' && (
        <LandingPage onGetStarted={handleGetStarted} />
      )}

      {currentView === 'onboarding' && (
        <Onboarding onComplete={handleOnboardingComplete} />
      )}

      {currentView === 'rooms' && (
        <RoomList onSelectRoom={handleSelectRoom} />
      )}

      {currentView === 'setup' && selectedRoomId && (
        <AgentSetup
          roomId={selectedRoomId}
          onComplete={handleSetupComplete}
          onBack={handleBackToRooms}
        />
      )}

      {currentView === 'chat' && selectedRoomId && (
        <ChatRoom
          roomId={selectedRoomId}
          onBack={handleBackToSetup}
          userProfileId={userProfileId}
        />
      )}
    </>
  );
}

export default App;
