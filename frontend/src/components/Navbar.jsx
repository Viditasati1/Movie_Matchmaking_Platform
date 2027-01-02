import { useEffect, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { Bell, LogOut, Ticket, PlusCircle, Clock } from "lucide-react";
import toast from "react-hot-toast";

export default function Navbar() {
  const navigate = useNavigate();
  const token = localStorage.getItem("token");
  const [notifications, setNotifications] = useState([]);
  const [showDropdown, setShowDropdown] = useState(false);

  useEffect(() => {
    if (!token) return;

    const ws = new WebSocket(
      `ws://127.0.0.1:8000/ws/notifications?token=${token}`
    );

    ws.onmessage = (event) => {
      try {
        const data = JSON.parse(event.data);
        setNotifications((prev) => [data, ...prev]);
        toast.success(`${data.title}: ${data.message}`, {
          duration: 5000,
        });
      } catch (err) {
        console.error("WebSocket message parse error:", err);
      }
    };

    ws.onclose = () => console.log("WebSocket disconnected");

    return () => ws.close();
  }, [token]);

  const handleLogout = () => {
    localStorage.removeItem("token");
    setNotifications([]);
    navigate("/login");
  };

  return (
    <nav className="bg-slate-900 text-white px-6 py-3 flex items-center justify-between shadow-md sticky top-0 z-50">
      <Link to="/" className="flex items-center gap-2 font-bold text-lg text-indigo-400">
        <Ticket className="w-6 h-6" />
        TicketMatch
      </Link>

      <div className="flex items-center gap-5">
        <Link to="/" className="hover:text-indigo-400 transition text-sm">
          Browse
        </Link>

        {token ? (
          <>
            <Link to="/sell" className="flex items-center gap-1 hover:text-indigo-400 transition text-sm">
              <PlusCircle className="w-4 h-4" /> Sell
            </Link>
            <Link to="/waitlist" className="flex items-center gap-1 hover:text-indigo-400 transition text-sm">
              <Clock className="w-4 h-4" /> Waitlist
            </Link>

            {/* Notification Bell */}
            <div className="relative">
              <button
                onClick={() => setShowDropdown((prev) => !prev)}
                className="relative p-1 hover:text-indigo-400 transition cursor-pointer"
              >
                <Bell className="w-5 h-5" />
                {notifications.length > 0 && (
                  <span className="absolute -top-1 -right-1 bg-red-500 text-white text-[10px] w-4 h-4 rounded-full flex items-center justify-center">
                    {notifications.length}
                  </span>
                )}
              </button>

              {showDropdown && (
                <div className="absolute right-0 mt-2 w-80 bg-white text-slate-800 rounded-lg shadow-xl border border-slate-200 p-3 z-50">
                  <div className="flex justify-between items-center pb-2 border-b">
                    <span className="font-semibold text-sm">Notifications</span>
                    {notifications.length > 0 && (
                      <button
                        onClick={() => setNotifications([])}
                        className="text-xs text-indigo-600 hover:underline cursor-pointer"
                      >
                        Clear
                      </button>
                    )}
                  </div>
                  <div className="max-h-60 overflow-y-auto mt-2 space-y-2">
                    {notifications.length === 0 ? (
                      <p className="text-xs text-slate-400 text-center py-4">
                        No new alerts
                      </p>
                    ) : (
                      notifications.map((n, idx) => (
                        <div key={idx} className="p-2 bg-indigo-50 rounded border border-indigo-100 text-xs">
                          <p className="font-semibold text-indigo-900">{n.title}</p>
                          <p className="text-slate-600 mt-0.5">{n.message}</p>
                        </div>
                      ))
                    )}
                  </div>
                </div>
              )}
            </div>

            <button
              onClick={handleLogout}
              className="flex items-center gap-1 text-red-400 hover:text-red-300 text-sm cursor-pointer"
            >
              <LogOut className="w-4 h-4" /> Logout
            </button>
          </>
        ) : (
          <Link
            to="/login"
            className="bg-indigo-600 hover:bg-indigo-500 px-4 py-1.5 rounded-md text-sm font-medium transition"
          >
            Login
          </Link>
        )}
      </div>
    </nav>
  );
}