import React, { useState, useEffect } from 'react';
import axios from 'axios';
import './styles/App.css'; // Import the CSS file

function App() {
    const [data, setData] = useState(null);
    const [deduction, setDeduction] = useState(null);
    const [comment, setComment] = useState("");

    useEffect(() => {
        fetchData();
    }, []);

    const fetchData = async () => {
        try {
            const response = await axios.get('http://127.0.0.1:8000/api/submission/', { withCredentials: true });
            setData(response.data);
            setDeduction(response.data.submission.deduction);
            setComment(response.data.submission.comment);
        } catch (error) {
            console.error('Error fetching data:', error);
        }
    };

    const handleSave = async (action) => {
        try {
            const response = await axios.put('http://127.0.0.1:8000/api/submission/', {
                "deduction": deduction,
                "comment": comment,
            }, { 
                withCredentials: true,
                headers: {
                    'Content-Type': 'application/json'
                }
            });

            if (response.status === 200) {
                handleNavigation(action);
            } else {
                console.error('Error saving data:', response);
            }
        } catch (error) {
            console.error('Error saving data:', error);
        }
    };

    const handleNavigation = async (action) => {
        try {
            const response = await axios.post('http://127.0.0.1:8000/api/submission/', { "action": action }, { withCredentials: true });
            setData(response.data);
            setDeduction(response.data.submission.deduction);
            setComment(response.data.submission.comment);
        } catch (error) {
            console.error('Error navigating:', error);
        }
    };

    return (
        <div>
            {data ? (
                <>
                    <h2>Sample ID: {data.current_sample_id}</h2>
                    <h2>Pattern ID: {data.current_pattern_id}</h2>
                    <h2>Case Count: {data.case_count}</h2>

                    <CodeDisplay title="Sample Code" code={data.submission.sample_code} />
                    <CodeDisplay title="Student Code" code={data.submission.student_code} />

                    <GradingSection 
                        deduction={deduction}
                        comment={comment}
                        onDeductionChange={setDeduction}
                        onCommentChange={setComment}
                    />

                    <Navigation 
                        onNext={() => handleSave('next')} 
                        onPrevious={() => handleSave('prev')} 
                        nextAvailable={data.next_available}
                        prevAvailable={data.prev_available}
                    />
                </>
            ) : (
                <p>Loading...</p>
            )}
        </div>
    );
}

function CodeDisplay({ title, code }) {
    return (
        <section>
            <h3>{title}</h3>
            <pre>
                <code>{code}</code>
            </pre>
        </section>
    );
}

function GradingSection({ deduction, comment, onDeductionChange, onCommentChange }) {
    const deductionOptions = [0, 0.5, 1, 1.5, 2];
    return (
        <section>
            <h1>Grading</h1>
            <div>
                {deductionOptions.map((value) => (
                    <button
                        key={value}
                        style={{ backgroundColor: deduction === value ? 'blue' : 'grey' }}
                        onClick={() => onDeductionChange(value)}
                    >
                        {value}
                    </button>
                ))}
            </div>
            <textarea 
                value={comment || ""}
                onChange={(e) => onCommentChange(e.target.value)}
                placeholder="Add your comment here"
            />
        </section>
    );
}

function Navigation({ onNext, onPrevious, nextAvailable, prevAvailable }) {
    return (
        <nav>
            {prevAvailable && <button onClick={onPrevious}>Previous</button>}
            {nextAvailable && <button onClick={onNext}>Next</button>}
        </nav>
    );
}

export default App;
