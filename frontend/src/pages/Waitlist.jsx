import { useEffect, useState } from "react";
import { Clock, MapPin, IndianRupee, CheckCircle2 } from "lucide-react";
import toast from "react-hot-toast";
import api from "../api";

export default function Waitlist() {
  const [entries, setEntries] = useState([]);
  const [loading, setLoading] = useState(true);
  const [submitting, setSubmitting] = useState(false);

  const [form, setForm] = useState({
    movie_name: "",
    theatre_name: "",
    preferred_show_time: "",
    max_price: "",
  });

  const fetchWaitlist = async () => {
    setLoading(true);
    try {
      const res = await api.get("/waitlist/");
      setEntries(res.data || []);
    } catch (err) {
      console.error(err);
      toast.error("Failed to load waitlist");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchWaitlist();
  }, []);

  const handleChange = (e) => {
    setForm((prev) => ({ ...prev, [e.target.name]: e.target.value }));
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setSubmitting(true);
    try {
      const payload = {
        ...form,
        max_price: Number(form.max_price),
        preferred_show_time: new Date(form.preferred_show_time).toISOString(),
      };
      await api.post("/waitlist/", payload);
      toast.success("Added to waitlist! We'll alert you on a match.");
      setForm({
        movie_name: "",
        theatre_name: "",
        preferred_show_time: "",
        max_price: "",
      });
      fetchWaitlist();
    } catch (err) {
      toast.error(err.response?.data?.detail || "Failed to join waitlist");
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="max-w-4xl mx-auto px-4 py-8 space-y-8">
      {/* Add Waitlist Form */}
      <div className="bg-white rounded-xl shadow-sm border border-slate-200 p-6">
        <h1 className="text-2xl font-bold text-slate-900 mb-1">Join Waitlist</h1>
        <p className="text-sm text-slate-500 mb-5">
          Get a real-time alert the second someone lists a matching ticket.
        </p>

        <form onSubmit={handleSubmit} className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <input
            type="text"
            name="movie_name"
            required
            placeholder="Movie name (e.g. Chhaava)"
            value={form.movie_name}
            onChange={handleChange}
            className="px-3 py-2 border border-slate-300 rounded-lg text-sm text-slate-900 focus:outline-none focus:ring-2 focus:ring-indigo-500"
          />
          <input
            type="text"
            name="theatre_name"
            required
            placeholder="Theatre name"
            value={form.theatre_name}
            onChange={handleChange}
            className="px-3 py-2 border border-slate-300 rounded-lg text-sm text-slate-900 focus:outline-none focus:ring-2 focus:ring-indigo-500"
          />
          <input
            type="datetime-local"
            name="preferred_show_time"
            required
            value={form.preferred_show_time}
            onChange={handleChange}
            className="px-3 py-2 border border-slate-300 rounded-lg text-sm text-slate-900 focus:outline-none focus:ring-2 focus:ring-indigo-500"
          />
          <input
            type="number"
            name="max_price"
            min="1"
            required
            placeholder="Max price (₹)"
            value={form.max_price}
            onChange={handleChange}
            className="px-3 py-2 border border-slate-300 rounded-lg text-sm text-slate-900 focus:outline-none focus:ring-2 focus:ring-indigo-500"
          />

          <button
            type="submit"
            disabled={submitting}
            className="md:col-span-2 bg-indigo-600 hover:bg-indigo-500 text-white font-medium py-2.5 rounded-lg transition disabled:opacity-50 cursor-pointer"
          >
            {submitting ? "Adding..." : "Add to Waitlist"}
          </button>
        </form>
      </div>

      {/* My Waitlist Entries */}
      <div>
        <h2 className="text-lg font-bold text-slate-900 mb-3">My Waitlist Alerts</h2>

        {loading ? (
          <p className="text-slate-500 text-sm">Loading waitlist...</p>
        ) : entries.length === 0 ? (
          <div className="bg-white border border-slate-200 rounded-xl p-8 text-center text-slate-500 text-sm">
            No active waitlist requests yet.
          </div>
        ) : (
          <div className="space-y-3">
            {entries.map((item) => (
              <div
                key={item.id}
                className="bg-white border border-slate-200 rounded-xl p-4 flex flex-col sm:flex-row sm:items-center justify-between gap-3 shadow-sm"
              >
                <div>
                  <h3 className="font-bold text-slate-900">{item.movie_name}</h3>
                  <div className="flex flex-wrap gap-4 text-xs text-slate-600 mt-1">
                    <span className="flex items-center gap-1">
                      <MapPin className="w-3.5 h-3.5 text-slate-400" />
                      {item.theatre_name}
                    </span>
                    <span className="flex items-center gap-1">
                      <Clock className="w-3.5 h-3.5 text-slate-400" />
                      {new Date(item.preferred_show_time).toLocaleString("en-IN", {
                        dateStyle: "medium",
                        timeStyle: "short",
                      })}
                    </span>
                    <span className="flex items-center gap-1">
                      <IndianRupee className="w-3.5 h-3.5 text-slate-400" />
                      Max ₹{item.max_price}
                    </span>
                  </div>
                </div>

                <span
                  className={`inline-flex items-center gap-1 text-xs font-semibold px-2.5 py-1 rounded-full w-fit ${
                    item.status === "NOTIFIED"
                      ? "bg-emerald-50 text-emerald-700"
                      : "bg-amber-50 text-amber-700"
                  }`}
                >
                  {item.status === "NOTIFIED" && (
                    <CheckCircle2 className="w-3.5 h-3.5" />
                  )}
                  {item.status}
                </span>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}