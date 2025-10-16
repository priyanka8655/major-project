import { useState } from "react";
import { useNavigate } from "react-router-dom";
import axios from "axios";

export default function Signup() {
  const navigate = useNavigate();

  // State for inputs
  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");

  const handleSignup = async (e) => {
    e.preventDefault();

    try {
      const res = await axios.post("http://127.0.0.1:5000/signup", {
        username: email,  // match backend field
        password: password
      });

      if (res.status === 200 || res.status === 201) {
        alert(res.data.message || "Account created successfully!");
        navigate("/login"); // redirect to login
      }
    } catch (err) {
      alert(err.response?.data?.message || "Signup failed. Try again.");
    }
  };

  return (
    <div className="min-h-screen flex flex-col items-center justify-center bg-gray-100 p-8">
      <h2 className="text-3xl font-bold mb-6">Signup</h2>

      <form className="flex flex-col gap-4 w-80" onSubmit={handleSignup}>
        <input
          type="text"
          placeholder="Full Name"
          className="p-3 border rounded-lg"
          required
          value={name}
          onChange={(e) => setName(e.target.value)}
        />

        <input
          type="email"
          placeholder="Email"
          className="p-3 border rounded-lg"
          required
          value={email}
          onChange={(e) => setEmail(e.target.value)}
        />

        <input
          type="password"
          placeholder="Password"
          className="p-3 border rounded-lg"
          required
          value={password}
          onChange={(e) => setPassword(e.target.value)}
        />

        <button
          type="submit"
          className="p-3 bg-green-500 text-white rounded-lg hover:bg-green-600"
        >
          Signup
        </button>
      </form>
    </div>
  );
}

