import { useState } from "react";
import { useNavigate } from "react-router-dom";
import toast from "react-hot-toast";
import api from "../api";

export default function SellTicket() {
  const navigate = useNavigate();
  const [loading, setLoading] = useState(false);

  // UPI state
  const [upiId, setUpiId] = useState("");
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

  const handleSaveUpi = async (e) => {
    e.preventDefault();
    const cleaned = upiId.trim();
    if (!cleaned || !cleaned.includes("@")) {
      toast.error("Valid UPI ID daalo (e.g. name@ybl)");
      return;
    }

    setSavingUpi(true);
    try {
      await api.patch("/users/me/upi", { upi_id: cleaned });
      toast.success("UPI ID saved successfully!");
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
        <h2 className="text-base font-bold text-slate-900 mb-1">
          Payout UPI ID
        </h2>
        <p className="text-xs text-slate-500 mb-3">
          Save or update your UPI ID so escrow payouts reach you smoothly.
        </p>

        <form onSubmit={handleSaveUpi} className="flex flex-col sm:flex-row gap-2">
          <input
            type="text"
            value={upiId}
            onChange={(e) => setUpiId(e.target.value)}
            placeholder="e.g. yourname@ybl"
            required
            className="flex-1 px-3 py-2 border border-slate-300 rounded-lg text-sm text-slate-900 focus:outline-none focus:ring-2 focus:ring-indigo-500"
          />
          <button
            type="submit"
            disabled={savingUpi}
            className="bg-slate-900 hover:bg-slate-800 text-white text-sm font-medium px-4 py-2 rounded-lg transition disabled:opacity-50 cursor-pointer whitespace-nowrap"
          >
            {savingUpi ? "Saving..." : "Save UPI"}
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