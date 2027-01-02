import { useState, useEffect } from "react";
import { useNavigate } from "react-router-dom";
import toast from "react-hot-toast";
import api from "../api";

export default function SellTicket() {
  const navigate = useNavigate();
  const [loading, setLoading] = useState(false);

  // UPI state
  const [upiId, setUpiId] = useState("");
  const [savedUpi, setSavedUpi] = useState(null);
  const [loadingUser, setLoadingUser] = useState(true);
  const [savingUpi, setSavingUpi] = useState(false);

  // Ticket form state
  const [form, setForm] = useState({
    movie_name: "",
    theatre_name: "",
    show_time: "",
    seat_numbers: "",
    booking_id: "",
    price: "",
    proof_url: "",
  });

  // Load current user's saved UPI ID on mount
  useEffect(() => {
    const fetchCurrentUser = async () => {
      try {
        const res = await api.get("/users/me");
        if (res.data?.upi_id) {
          setSavedUpi(res.data.upi_id);
        }
      } catch (err) {
        console.error("Failed to fetch user profile:", err);
      } finally {
        setLoadingUser(false);
      }
    };
    fetchCurrentUser();
  }, []);

  const handleSaveUpi = async (e) => {
    e.preventDefault();
    const cleaned = upiId.trim().toLowerCase();

    if (!cleaned || !cleaned.includes("@")) {
      toast.error("Valid UPI ID daalo (e.g. name@ybl)");
      return;
    }

    setSavingUpi(true);
    try {
      const res = await api.patch("/users/me/upi", { upi_id: cleaned });
      setSavedUpi(res.data.upi_id);

      if (res.data.already_saved) {
        toast(res.data.message, { icon: "ℹ️" });
      } else {
        toast.success(res.data.message || "UPI ID updated successfully.");
      }
      setUpiId("");
    } catch (err) {
      toast.error(err.response?.data?.detail || "Failed to update UPI ID");
    } finally {
      setSavingUpi(false);
    }
  };

  const handleChange = (e) => {
    setForm((prev) => ({ ...prev, [e.target.name]: e.target.value }));
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    try {
      const payload = {
        ...form,
        price: Number(form.price),
        show_time: new Date(form.show_time).toISOString(),
      };
      await api.post("/tickets/", payload);
      toast.success("Ticket listed! Matching waitlist buyers notified.");
      navigate("/");
    } catch (err) {
      toast.error(err.response?.data?.detail || "Failed to list ticket");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="max-w-xl mx-auto px-4 py-8 space-y-6">
      {/* Payout UPI ID Card */}
      <div className="bg-white rounded-xl shadow-sm border border-slate-200 p-5">
        <div className="flex items-center justify-between mb-1">
          <h2 className="text-base font-bold text-slate-900">Payout UPI ID</h2>
          {!loadingUser && (
            savedUpi ? (
              <span className="text-xs font-medium bg-emerald-50 text-emerald-700 border border-emerald-200 px-2.5 py-0.5 rounded-full">
                Saved: {savedUpi}
              </span>
            ) : (
              <span className="text-xs font-medium bg-amber-50 text-amber-700 border border-amber-200 px-2.5 py-0.5 rounded-full">
                Not set
              </span>
            )
          )}
        </div>
        <p className="text-xs text-slate-500 mb-3">
          {savedUpi
            ? "Your escrow payouts will be sent here. Enter a new UPI ID to update it."
            : "Add your UPI ID so escrow payouts reach you smoothly."}
        </p>

        <form onSubmit={handleSaveUpi} className="flex flex-col sm:flex-row gap-2">
          <input
            type="text"
            value={upiId}
            onChange={(e) => setUpiId(e.target.value)}
            placeholder={savedUpi ? `Update from ${savedUpi}` : "e.g. yourname@ybl"}
            required
            className="flex-1 px-3 py-2 border border-slate-300 rounded-lg text-sm text-slate-900 focus:outline-none focus:ring-2 focus:ring-indigo-500"
          />
          <button
            type="submit"
            disabled={savingUpi}
            className="bg-slate-900 hover:bg-slate-800 text-white text-sm font-medium px-4 py-2 rounded-lg transition disabled:opacity-50 cursor-pointer whitespace-nowrap"
          >
            {savingUpi ? "Saving..." : savedUpi ? "Update UPI" : "Save UPI"}
          </button>
        </form>
      </div>

      {/* Sell Ticket Form */}
      <div className="bg-white rounded-xl shadow-sm border border-slate-200 p-6">
        <h1 className="text-2xl font-bold text-slate-900 mb-1">Sell a Ticket</h1>
        <p className="text-sm text-slate-500 mb-6">
          List your spare movie ticket. Matching waitlist buyers get alerted instantly.
        </p>

        <form onSubmit={handleSubmit} className="space-y-4">
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div>
              <label className="block text-sm font-medium text-slate-700 mb-1">
                Movie Name
              </label>
              <input
                type="text"
                name="movie_name"
                required
                value={form.movie_name}
                onChange={handleChange}
                placeholder="Chhaava"
                className="w-full px-3 py-2 border border-slate-300 rounded-lg text-sm text-slate-900 focus:outline-none focus:ring-2 focus:ring-indigo-500"
              />
            </div>

            <div>
              <label className="block text-sm font-medium text-slate-700 mb-1">
                Theatre Name
              </label>
              <input
                type="text"
                name="theatre_name"
                required
                value={form.theatre_name}
                onChange={handleChange}
                placeholder="INOX South Avenue"
                className="w-full px-3 py-2 border border-slate-300 rounded-lg text-sm text-slate-900 focus:outline-none focus:ring-2 focus:ring-indigo-500"
              />
            </div>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div>
              <label className="block text-sm font-medium text-slate-700 mb-1">
                Show Time
              </label>
              <input
                type="datetime-local"
                name="show_time"
                required
                value={form.show_time}
                onChange={handleChange}
                className="w-full px-3 py-2 border border-slate-300 rounded-lg text-sm text-slate-900 focus:outline-none focus:ring-2 focus:ring-indigo-500"
              />
            </div>

            <div>
              <label className="block text-sm font-medium text-slate-700 mb-1">
                Price (₹)
              </label>
              <input
                type="number"
                name="price"
                min="1"
                required
                value={form.price}
                onChange={handleChange}
                placeholder="380"
                className="w-full px-3 py-2 border border-slate-300 rounded-lg text-sm text-slate-900 focus:outline-none focus:ring-2 focus:ring-indigo-500"
              />
            </div>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div>
              <label className="block text-sm font-medium text-slate-700 mb-1">
                Seat Numbers
              </label>
              <input
                type="text"
                name="seat_numbers"
                required
                value={form.seat_numbers}
                onChange={handleChange}
                placeholder="G12, G13"
                className="w-full px-3 py-2 border border-slate-300 rounded-lg text-sm text-slate-900 focus:outline-none focus:ring-2 focus:ring-indigo-500"
              />
            </div>

            <div>
              <label className="block text-sm font-medium text-slate-700 mb-1">
                Booking ID
              </label>
              <input
                type="text"
                name="booking_id"
                required
                value={form.booking_id}
                onChange={handleChange}
                placeholder="BMS123456"
                className="w-full px-3 py-2 border border-slate-300 rounded-lg text-sm text-slate-900 focus:outline-none focus:ring-2 focus:ring-indigo-500"
              />
            </div>
          </div>

          <div>
            <label className="block text-sm font-medium text-slate-700 mb-1">
              Proof URL (Screenshot link)
            </label>
            <input
              type="url"
              name="proof_url"
              required
              value={form.proof_url}
              onChange={handleChange}
              placeholder="https://example.com/ticket-proof.png"
              className="w-full px-3 py-2 border border-slate-300 rounded-lg text-sm text-slate-900 focus:outline-none focus:ring-2 focus:ring-indigo-500"
            />
          </div>

          <button
            type="submit"
            disabled={loading}
            className="w-full bg-indigo-600 hover:bg-indigo-500 text-white font-medium py-2.5 rounded-lg transition disabled:opacity-50 cursor-pointer"
          >
            {loading ? "Listing ticket..." : "List Ticket"}
          </button>
        </form>
      </div>
    </div>
  );
}