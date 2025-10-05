import React, { useState, useRef } from 'react';
import { motion } from 'framer-motion';
import { FaMicrophone, FaPlay, FaStopCircle, FaExchangeAlt, FaVolumeUp } from 'react-icons/fa';
import { BsFileText, BsTextareaT } from 'react-icons/bs';

const App = () => {
  const [inputText, setInputText] = useState('');
  const [outputText, setOutputText] = useState('');
  const [sourceLanguage, setSourceLanguage] = useState('en');
  const [targetLanguage, setTargetLanguage] = useState('es');
  const [isRecording, setIsRecording] = useState(false);
  const [mode, setMode] = useState('text'); // 'text', 'speech-to-text', 'text-to-speech'
  const [isLoading, setIsLoading] = useState(false);
  const [recordingStatus, setRecordingStatus] = useState(''); // 'starting', 'recording', 'processing', 'idle'

  // Refs for managing recording state and cleanup
  const mediaRecorderRef = useRef(null);
  const streamRef = useRef(null);
  const timeoutRef = useRef(null);

  const languages = [
    { code: 'en', name: 'English' },
    { code: 'es', name: 'Spanish' },
    { code: 'fr', name: 'French' },
    { code: 'de', name: 'German' },
    { code: 'it', name: 'Italian' },
    { code: 'pt', name: 'Portuguese' },
    { code: 'ru', name: 'Russian' },
    { code: 'zh', name: 'Chinese' },
    { code: 'ja', name: 'Japanese' },
    { code: 'ko', name: 'Korean' },
    { code: 'ar', name: 'Arabic' },
    { code: 'hi', name: 'Hindi' }
  ];

  const handleTranslate = async () => {
    if (!inputText.trim()) {
      console.log('No input text provided');
      return;
    }
    
    console.log('Starting translation...');
    setIsLoading(true);
    
    try {
      console.log('Sending request to backend:', {
        text: inputText,
        source_lang: sourceLanguage,
        target_lang: targetLanguage,
      });
      
      const response = await fetch('http://localhost:5000/translate', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          text: inputText,
          source_lang: sourceLanguage,
          target_lang: targetLanguage,
        }),
      });
      
      console.log('Response status:', response.status);
      
      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }
      
      const data = await response.json();
      console.log('Translation response data:', data);
      
      if (data.translation) {
        setOutputText(data.translation);
        console.log('Translation successful:', data.translation);
      } else {
        console.error('No translation in response:', data);
        alert('Translation failed: No translation returned');
      }
    } catch (error) {
      console.error('Translation error:', error);
      alert(`Translation failed: ${error.message}`);
    } finally {
      setIsLoading(false);
    }
  };



  // Optimized speech recognition with better state management
  const handleSpeechToText = async () => {
    // Check if currently recording and stop if needed
    if (isRecording || recordingStatus === 'recording' || recordingStatus === 'starting') {
      console.log('🛑 Stopping recording...');
      
      // Stop the MediaRecorder if it exists
      if (mediaRecorderRef.current && mediaRecorderRef.current.state === 'recording') {
        mediaRecorderRef.current.stop();
      }
      
      // Clean up the stream
      if (streamRef.current) {
        streamRef.current.getTracks().forEach(track => track.stop());
      }
      
      // Clear any pending timeouts
      if (timeoutRef.current) {
        clearTimeout(timeoutRef.current);
      }
      
      setIsRecording(false);
      setRecordingStatus('idle');
      return;
    }

    // Use refs to prevent race conditions and manage cleanup
    const recordingStateRef = { current: true };
    
    const cleanup = () => {
      if (timeoutRef.current) clearTimeout(timeoutRef.current);
      if (mediaRecorderRef.current && mediaRecorderRef.current.state === 'recording') {
        mediaRecorderRef.current.stop();
      }
      if (streamRef.current) {
        streamRef.current.getTracks().forEach(track => track.stop());
      }
      if (recordingStateRef.current) {
        recordingStateRef.current = false;
        setIsRecording(false);
        setRecordingStatus('idle');
      }
      
      // Clear refs
      mediaRecorderRef.current = null;
      streamRef.current = null;
      timeoutRef.current = null;
    };

    // First, try SambaNova Whisper API
    try {
      console.log('🎤 Attempting SambaNova Whisper speech recognition...');
      setRecordingStatus('starting');
      
      // Request microphone access with error handling
      streamRef.current = await navigator.mediaDevices.getUserMedia({ audio: true });
      
      // Create MediaRecorder with optimized settings for speech
      mediaRecorderRef.current = new MediaRecorder(streamRef.current, {
        mimeType: 'audio/webm;codecs=opus',
        audioBitsPerSecond: 64000 // Reduced for faster upload/processing
      });
      
      const audioChunks = [];
      
      mediaRecorderRef.current.ondataavailable = (event) => {
        if (event.data.size > 0) {
          audioChunks.push(event.data);
        }
      };
      
      mediaRecorderRef.current.onstop = async () => {
        if (!recordingStateRef.current) return; // Prevent double processing
        
        console.log('🎵 Audio recording stopped, processing...');
        setRecordingStatus('processing');
        
        if (audioChunks.length === 0) {
          console.log('⚠️ No audio data captured');
          cleanup();
          return;
        }
        
        // Create audio blob from chunks
        const audioBlob = new Blob(audioChunks, { type: 'audio/webm' });
        
        // Create FormData to send to backend
        const formData = new FormData();
        formData.append('audio', audioBlob, 'recording.webm');
        
        try {
          console.log('📡 Sending audio to SambaNova Whisper API...');
          const response = await fetch('http://localhost:5000/transcribe', {
            method: 'POST',
            body: formData,
            signal: AbortSignal.timeout(15000) // 15 second timeout
          });
          
          if (!response.ok) {
            const errorData = await response.json().catch(() => ({ message: 'Transcription failed' }));
            throw new Error(errorData.message || 'Transcription failed');
          }
          
          const data = await response.json();
          console.log('✅ Transcription result:', data);
          
          if (data.text) {
            // Check if it's the fallback message
            if (data.text.includes('sample transcription') || data.text.includes('demonstration')) {
              console.log('📝 Received fallback transcription');
              alert('Note: Using demonstration mode. In production, this would use actual speech recognition.');
            }
            setInputText(data.text);
          } else {
            throw new Error('No transcription text received');
          }
          
        } catch (error) {
          console.error('❌ SambaNova transcription error:', error);
          if (recordingStateRef.current) {
            // Fall back to browser speech recognition
            console.log('🔄 Falling back to browser speech recognition...');
            cleanup();
            await useBrowserSpeechRecognition();
            return;
          }
        } finally {
          cleanup();
        }
      };
      
      // Start recording
      console.log('🔴 Starting audio recording...');
      setIsRecording(true);
      setRecordingStatus('recording');
      mediaRecorderRef.current.start(500); // Collect data every 500ms for faster response
      
      // Auto-stop after 6 seconds for faster response
      timeoutRef.current = setTimeout(() => {
        if (mediaRecorderRef.current && mediaRecorderRef.current.state === 'recording') {
          console.log('⏰ Recording timeout reached, stopping...');
          mediaRecorderRef.current.stop();
        }
      }, 6000);
      
    } catch (error) {
      console.error('❌ SambaNova speech recognition initialization failed:', error);
      cleanup();
      
      if (error.name === 'NotAllowedError' || error.name === 'NotFoundError' || error.name === 'NotReadableError') {
        const errorMessages = {
          'NotAllowedError': 'Microphone access denied. Please allow microphone access in your browser settings.',
          'NotFoundError': 'No microphone found. Please check your audio device.',
          'NotReadableError': 'Microphone is already in use by another application.'
        };
        alert(`Failed to start speech recognition: ${errorMessages[error.name]}`);
      } else if (error.name === 'AbortError') {
        console.log('🛑 Request was aborted');
      } else {
        // Try browser fallback for other errors
        console.log('🔄 Trying browser speech recognition fallback...');
        await useBrowserSpeechRecognition();
      }
    }
  };

  // Optimized browser-based speech recognition fallback
  const useBrowserSpeechRecognition = async () => {
    console.log('🌐 Using browser speech recognition fallback...');
    
    if (!('webkitSpeechRecognition' in window) && !('SpeechRecognition' in window)) {
      alert('Speech recognition is not supported in your browser. Please use Chrome, Edge, or Safari.');
      return;
    }
    
    const recognitionRef = { current: null };
    let timeoutId = null;
    
    const cleanup = () => {
      if (timeoutId) clearTimeout(timeoutId);
      if (recognitionRef.current) {
        recognitionRef.current.stop();
      }
      setIsRecording(false);
      setRecordingStatus('idle');
    };
    
    try {
      const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
      const recognition = new SpeechRecognition();
      recognitionRef.current = recognition;
      
      console.log('🎯 Browser speech recognition initialized:', recognition);
      console.log('🗣️ Setting language to:', sourceLanguage);
      
      // Optimized settings for faster response
      recognition.lang = sourceLanguage;
      recognition.continuous = false;
      recognition.interimResults = false;
      recognition.maxAlternatives = 1;
      
      // Auto-stop after 4 seconds for faster response
      timeoutId = setTimeout(() => {
        if (recognitionRef.current && recognitionRef.current.state === 'recording') {
          console.log('⏱️ Browser recognition timeout, stopping...');
          recognitionRef.current.stop();
        }
      }, 4000);
      
      recognition.onstart = () => {
        console.log('🔴 Browser speech recognition started');
        setIsRecording(true);
        setRecordingStatus('recording');
      };
      
      recognition.onresult = (event) => {
        if (!event.results || event.results.length === 0) return;
        
        console.log('📝 Browser speech recognition result:', event.results);
        const transcript = event.results[0][0].transcript;
        console.log('🎯 Browser transcript:', transcript);
        
        if (transcript && transcript.trim()) {
          setInputText(transcript);
        }
        
        // Stop immediately after getting result for faster response
        if (recognitionRef.current) {
          recognitionRef.current.stop();
        }
      };
      
      recognition.onerror = (event) => {
        console.error('❌ Browser speech recognition error:', event.error);
        
        // Handle specific errors without alerts for better UX
        switch (event.error) {
          case 'no-speech':
            console.log('🤫 No speech detected');
            break;
          case 'audio-capture':
            alert('No microphone found or microphone access denied.');
            break;
          case 'not-allowed':
            alert('Microphone access denied. Please allow microphone access.');
            break;
          case 'network':
            alert('Network error. Please check your internet connection.');
            break;
          case 'aborted':
            console.log('🛑 Speech recognition was aborted');
            break;
          default:
            console.log('❓ Unknown error:', event.error);
        }
        
        cleanup();
      };
      
      recognition.onend = () => {
        console.log('🏁 Browser speech recognition ended');
        cleanup();
      };
      
      console.log('🚀 Starting browser speech recognition...');
      recognition.start();
      
    } catch (error) {
      console.error('💥 Browser speech recognition failed:', error);
      alert(`Speech recognition failed: ${error.message}`);
      cleanup();
    }
  };

  const handleTextToSpeech = (text, language) => {
    const utterance = new SpeechSynthesisUtterance(text);
    utterance.lang = language;
    window.speechSynthesis.speak(utterance);
  };

  const swapLanguages = () => {
    setSourceLanguage(targetLanguage);
    setTargetLanguage(sourceLanguage);
    setInputText(outputText);
    setOutputText(inputText);
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-gray-900 via-blue-900 to-gray-900 text-white p-4 md:p-8">
      <div className="max-w-6xl mx-auto">
        <motion.h1 
          className="text-4xl md:text-5xl font-bold text-center mb-8 font-display"
          initial={{ opacity: 0, y: -20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.5 }}
        >
          Universal Translator
        </motion.h1>

        {/* Mode Selection */}
        <div className="flex justify-center gap-4 mb-8">
          <motion.button
            whileHover={{ scale: 1.05 }}
            whileTap={{ scale: 0.95 }}
            className={`p-3 rounded-lg flex items-center gap-2 ${mode === 'text' ? 'bg-blue-600' : 'bg-gray-700'}`}
            onClick={() => setMode('text')}
          >
            <BsTextareaT /> Text
          </motion.button>
          <motion.button
            whileHover={{ scale: 1.05 }}
            whileTap={{ scale: 0.95 }}
            className={`p-3 rounded-lg flex items-center gap-2 ${mode === 'speech-to-text' ? 'bg-blue-600' : 'bg-gray-700'}`}
            onClick={() => setMode('speech-to-text')}
          >
            <FaMicrophone /> Speech to Text
          </motion.button>
          <motion.button
            whileHover={{ scale: 1.05 }}
            whileTap={{ scale: 0.95 }}
            className={`p-3 rounded-lg flex items-center gap-2 ${mode === 'text-to-speech' ? 'bg-blue-600' : 'bg-gray-700'}`}
            onClick={() => setMode('text-to-speech')}
          >
            <FaVolumeUp /> Text to Speech
          </motion.button>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          {/* Source */}
          <motion.div
            className="space-y-4"
            initial={{ opacity: 0, x: -20 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ duration: 0.5 }}
          >
            <div className="flex justify-between items-center">
              <select
                value={sourceLanguage}
                onChange={(e) => setSourceLanguage(e.target.value)}
                className="bg-gray-700 rounded-lg p-2 outline-none focus:ring-2 focus:ring-blue-500"
              >
                {languages.map(lang => (
                  <option key={lang.code} value={lang.code}>{lang.name}</option>
                ))}
              </select>
              {mode === 'speech-to-text' && (
                <motion.button
                  whileHover={{ scale: 1.1 }}
                  whileTap={{ scale: 0.9 }}
                  className={`p-3 rounded-full transition-all duration-200 ${
                    recordingStatus === 'recording' 
                      ? 'bg-red-600 animate-pulse shadow-lg shadow-red-500/50' 
                      : recordingStatus === 'starting' || recordingStatus === 'processing'
                      ? 'bg-yellow-500 cursor-not-allowed animate-pulse shadow-lg shadow-yellow-500/50'
                      : 'bg-blue-600 hover:bg-blue-700'
                  }`}
                  onClick={handleSpeechToText}
                  disabled={isLoading || recordingStatus === 'starting' || recordingStatus === 'processing'}
                  title={
                    recordingStatus === 'starting' ? 'Initializing...' :
                    recordingStatus === 'recording' ? 'Click to stop recording' :
                    recordingStatus === 'processing' ? 'Processing...' :
                    'Click to start recording'
                  }
                >
                  {recordingStatus === 'recording' ? (
                    <div className="flex items-center justify-center">
                      <FaStopCircle className="text-white" />
                    </div>
                  ) : recordingStatus === 'starting' || recordingStatus === 'processing' ? (
                    <div className="flex items-center justify-center">
                      <FaMicrophone className="text-white animate-pulse" />
                    </div>
                  ) : (
                    <FaMicrophone className="text-white" />
                  )}
                </motion.button>
              )}
            </div>
            
            {/* Recording Status Indicator */}
            {recordingStatus !== 'idle' && (
              <motion.div 
                initial={{ opacity: 0, y: -10 }}
                animate={{ opacity: 1, y: 0 }}
                className="text-center"
              >
                <div className={`inline-flex items-center gap-2 px-3 py-1 rounded-full text-sm ${
                  recordingStatus === 'starting' ? 'bg-yellow-500/20 text-yellow-300' :
                  recordingStatus === 'recording' ? 'bg-red-500/20 text-red-300' :
                  recordingStatus === 'processing' ? 'bg-blue-500/20 text-blue-300' :
                  'bg-gray-500/20 text-gray-300'
                }`}>
                  <div className={`w-2 h-2 rounded-full ${
                    recordingStatus === 'starting' ? 'bg-yellow-400 animate-pulse' :
                    recordingStatus === 'recording' ? 'bg-red-400 animate-pulse' :
                    recordingStatus === 'processing' ? 'bg-blue-400 animate-spin' :
                    'bg-gray-400'
                  }`} />
                  {
                    recordingStatus === 'starting' ? 'Initializing...' :
                    recordingStatus === 'recording' ? 'Recording...' :
                    recordingStatus === 'processing' ? 'Processing...' :
                    'Ready'
                  }
                </div>
              </motion.div>
            )}
            
            <textarea
              value={inputText}
              onChange={(e) => setInputText(e.target.value)}
              className="w-full h-48 bg-gray-800/50 backdrop-blur rounded-lg p-4 outline-none focus:ring-2 focus:ring-blue-500"
              placeholder="Enter text to translate..."
            />
          </motion.div>

          {/* Swap Button */}
          <motion.button
            className="absolute left-1/2 top-1/2 transform -translate-x-1/2 -translate-y-1/2 md:block hidden"
            whileHover={{ scale: 1.2, rotate: 180 }}
            whileTap={{ scale: 0.8 }}
            onClick={swapLanguages}
          >
            <FaExchangeAlt className="text-2xl text-blue-400" />
          </motion.button>

          {/* Target */}
          <motion.div
            className="space-y-4"
            initial={{ opacity: 0, x: 20 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ duration: 0.5 }}
          >
            <div className="flex justify-between items-center">
              <select
                value={targetLanguage}
                onChange={(e) => setTargetLanguage(e.target.value)}
                className="bg-gray-700 rounded-lg p-2 outline-none focus:ring-2 focus:ring-blue-500"
              >
                {languages.map(lang => (
                  <option key={lang.code} value={lang.code}>{lang.name}</option>
                ))}
              </select>
              {mode === 'text-to-speech' && outputText && (
                <motion.button
                  whileHover={{ scale: 1.1 }}
                  whileTap={{ scale: 0.9 }}
                  className="p-3 rounded-full bg-blue-600"
                  onClick={() => handleTextToSpeech(outputText, targetLanguage)}
                >
                  <FaPlay />
                </motion.button>
              )}
            </div>
            <textarea
              value={outputText}
              readOnly
              className="w-full h-48 bg-gray-800/50 backdrop-blur rounded-lg p-4"
              placeholder="Translation will appear here..."
            />
          </motion.div>
        </div>

        {/* Translate Button */}
        <motion.button
          className="mt-8 px-8 py-3 bg-blue-600 rounded-lg font-semibold w-full md:w-auto mx-auto block"
          whileHover={{ scale: 1.05 }}
          whileTap={{ scale: 0.95 }}
          onClick={handleTranslate}
          disabled={isLoading || !inputText.trim()}
        >
          {isLoading ? 'Translating...' : 'Translate'}
        </motion.button>
      </div>
    </div>
  );
};

export default App;