import React, { useState, useEffect } from 'react';
import { motion } from 'framer-motion';
import axios from 'axios';
import styled from 'styled-components';

// Styled Components
const TranslationContainer = styled(motion.div)`
  width: 100%;
  max-width: 960px;
  background-color: rgba(26, 32, 44, 0.8); /* Dark background with transparency */
  backdrop-filter: blur(10px);
  border-radius: 20px;
  box-shadow: 0 10px 30px rgba(0, 0, 0, 0.5);
  padding: 40px;
  display: flex;
  flex-direction: column;
  gap: 30px;
  border: 1px solid rgba(71, 85, 105, 0.5);
`;

const InputOutputContainer = styled.div`
  display: grid;
  grid-template-columns: 1fr;
  gap: 25px;

  @media (min-width: 768px) {
    grid-template-columns: 1fr 1fr;
  }
`;

const TextArea = styled.textarea`
  width: 100%;
  height: 200px;
  padding: 20px;
  background-color: rgba(45, 55, 72, 0.7); /* Slightly lighter dark background */
  border-radius: 12px;
  border: 1px solid rgba(71, 85, 105, 0.6);
  color: #e2e8f0;
  font-size: 1rem;
  line-height: 1.5;
  resize: vertical;
  transition: all 0.3s ease;

  &:focus {
    outline: none;
    border-color: #63b3ed; /* Primary color for focus */
    box-shadow: 0 0 0 3px rgba(99, 179, 237, 0.5);
  }

  &::placeholder {
    color: #a0aec0;
  }

  &.output {
    background-color: rgba(29, 36, 48, 0.7); /* Even darker for output */
  }
`;

const ControlsContainer = styled.div`
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 20px;

  @media (min-width: 640px) {
    flex-direction: row;
    justify-content: center;
  }
`;

const LanguageSelect = styled.select`
  padding: 12px 20px;
  background-color: rgba(45, 55, 72, 0.7);
  border-radius: 12px;
  border: 1px solid rgba(71, 85, 105, 0.6);
  color: #e2e8f0;
  font-size: 1rem;
  cursor: pointer;
  appearance: none; /* Remove default select arrow */
  background-image: url('data:image/svg+xml;charset=US-ASCII,%3Csvg%20xmlns%3D%22http%3A%2F%2Fwww.w3.org%2F2000%2Fsvg%22%20width%3D%22292.4%22%20height%3D%22292.4%22%20viewBox%3D%220%200%20292.4%20292.4%22%3E%3Cpath%20fill%3D%22%23e2e8f0%22%20d%3D%22M287%20197.9l-131.3-131.3c-4.1-4.1-10.8-4.1-14.9%200L5.4%20197.9c-4.1%204.1-4.1%2010.8%200%2014.9s10.8%204.1%2014.9%200l123.9-123.9c4.1-4.1%2010.8-4.1%2014.9%200l123.9%20123.9c4.1%204.1%2010.8%204.1%2014.9%200s4.2-10.8%200.1-14.9z%22%2F%3E%3C%2Fsvg%3E');
  background-repeat: no-repeat;
  background-position: right 15px top 50%;
  background-size: 12px;
  transition: all 0.3s ease;

  &:focus {
    outline: none;
    border-color: #63b3ed;
    box-shadow: 0 0 0 3px rgba(99, 179, 237, 0.5);
  }
`;

const TranslateButton = styled.button`
  padding: 12px 30px;
  background-color: #63b3ed; /* Primary color */
  color: #ffffff;
  font-size: 1.1rem;
  font-weight: bold;
  border: none;
  border-radius: 12px;
  cursor: pointer;
  transition: all 0.3s ease;

  &:hover {
    background-color: #4299e1; /* Darker shade on hover */
    box-shadow: 0 5px 15px rgba(99, 179, 237, 0.4);
  }

  &:disabled {
    background-color: #4a5568;
    cursor: not-allowed;
    box-shadow: none;
  }
`;

const ErrorMessage = styled.div`
  color: #fc8181; /* Red color for errors */
  font-size: 0.9rem;
  margin-bottom: 15px;
  text-align: center;
`;

const Translator = () => {
  const [inputText, setInputText] = useState('');
  const [translatedText, setTranslatedText] = useState('');
  const [sourceLang, setSourceLang] = useState('auto');
  const [targetLang, setTargetLang] = useState('es');
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState('');
  const [languages, setLanguages] = useState([]);
  const [isServerReady, setIsServerReady] = useState(false);

  useEffect(() => {
    const checkServerAndFetchLanguages = async () => {
      try {
        // First check if server is ready
        const healthCheck = await axios.get('http://localhost:5000/health');
        if (healthCheck.data.status === 'healthy') {
          setIsServerReady(true);
          
          // Then fetch languages
          const response = await axios({
            method: 'get',
            url: 'http://localhost:5000/languages',
            headers: {
              'Accept': 'application/json'
            },
            timeout: 5000
          });
          
          if (response.data && response.data.languages) {
            setLanguages(response.data.languages);
            // Set default target language if available
            if (response.data.languages.length > 0) {
              const spanish = response.data.languages.find(lang => lang.code === 'es');
              if (spanish) {
                setTargetLang(spanish.code);
              } else {
                setTargetLang(response.data.languages[0].code);
              }
            }
          } else {
            setError('Invalid response from language service');
          }
        } else {
          setError('Translation server is not ready');
        }
      } catch (err) {
        console.error('Error checking server or fetching languages:', err);
        if (err.response) {
          setError(`Server error: ${err.response.data.message || 'Unknown error'}`);
        } else if (err.request) {
          setError('Cannot connect to translation server. Please check if the server is running.');
        } else {
          setError('Failed to connect to translation server. Please try again later.');
        }
        setIsServerReady(false);
      }
    };

    checkServerAndFetchLanguages();
  }, []);

  const handleTranslate = async () => {
    if (!inputText.trim()) {
      setError('Please enter text to translate');
      return;
    }

    if (!targetLang) {
      setError('Please select a target language');
      return;
    }

    setIsLoading(true);
    setError('');
    setTranslatedText('');

    try {
      // First check if the server is ready
      // Ensure server is ready before attempting translation
      if (!isServerReady) {
        setError('Translation server is not ready. Please wait or check the server status.');
        return;
      }
      
      // Now try the translation
      const response = await axios({
        method: 'post',
        url: 'http://localhost:5000/translate',
        data: {
          text: inputText.trim(),
          source_lang: sourceLang || 'auto',
          target_lang: targetLang
        },
        headers: {
          'Content-Type': 'application/json',
          'Accept': 'application/json'
        },
        timeout: 15000 // 15 second timeout
      });

      if (response.data && response.data.translation) {
        setTranslatedText(response.data.translation);
      } else if (response.data && response.data.error) {
        setError(response.data.message || 'Translation failed');
      } else {
        setError('Invalid response from translation service');
      }
    } catch (err) {
      console.error('Translation error:', err);
      if (err.response) {
        setError(`Translation failed: ${err.response.data.message || 'Server error'}`);
      } else if (err.request) {
        setError('Cannot connect to translation service. Please check if the server is running.');
      } else {
        setError('Failed to translate. Please try again.');
      }
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <TranslationContainer
      initial={{ opacity: 0, y: 50 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.7 }}
    >
      <InputOutputContainer>
        {/* Input Text Area */}
        <div>
          <TextArea
            placeholder="Enter text to translate..."
            value={inputText}
            onChange={(e) => setInputText(e.target.value)}
          />
        </div>

        {/* Output Text Area */}
        <div>
          <TextArea
            className="output"
            placeholder="Translation will appear here..."
            value={translatedText}
            readOnly
          />
        </div>
      </InputOutputContainer>

      {/* Controls */}
      <ControlsContainer>
        {error && (
          <ErrorMessage>{error}</ErrorMessage>
        )}
        <div style={{ display: 'flex', gap: '15px', alignItems: 'center' }}>
          <LanguageSelect
            value={sourceLang}
            onChange={(e) => setSourceLang(e.target.value)}
          >
            <option value="auto">Detect Language</option>
            {languages.map((lang) => (
              <option key={lang.code} value={lang.code}>
                {lang.name}
              </option>
            ))}
          </LanguageSelect>
          <LanguageSelect
            value={targetLang}
            onChange={(e) => setTargetLang(e.target.value)}
          >
            {languages.map((lang) => (
              <option key={lang.code} value={lang.code}>
                {lang.name}
              </option>
            ))}
          </LanguageSelect>
          <TranslateButton
            onClick={handleTranslate}
            disabled={isLoading || !inputText || !targetLang}
          >
            {isLoading ? 'Translating...' : 'Translate'}
          </TranslateButton>
        </div>
      </ControlsContainer>
    </TranslationContainer>
  );
};

export default Translator;