#nullable enable
// Intrebarea standard SA-MP "i": cati jucatori sunt pe server.
using System;
using System.IO;
using System.Net;
using System.Net.Sockets;
using System.Text;
using System.Threading.Tasks;

namespace UrbanRomania
{
    public class StareServer { public bool pornit; public int online, maxim, ping; }

    public static class Server
    {
        public static byte[] Cerere(IPAddress ip, int port)
        {
            var p = new byte[11];
            Encoding.ASCII.GetBytes("SAMP").CopyTo(p, 0);
            ip.GetAddressBytes().CopyTo(p, 4);
            p[8] = (byte)port; p[9] = (byte)(port >> 8); p[10] = (byte)'i';
            return p;
        }

        public static StareServer Citeste(byte[] r)
        {
            // antet 11 octeti, parola 1, online 2, maxim 2
            if (r.Length < 16 || r[0] != 'S' || r[1] != 'A' || r[2] != 'M' || r[3] != 'P' || r[10] != 'i') return new StareServer();
            return new StareServer { pornit = true, online = r[12] | r[13] << 8, maxim = r[14] | r[15] << 8 };
        }

        public static async Task<StareServer> Intreaba(string gazda, int port)
        {
            try
            {
                var ip = Array.Find(await Dns.GetHostAddressesAsync(gazda), a => a.AddressFamily == AddressFamily.InterNetwork);
                if (ip == null) return new StareServer();
                using (var u = new UdpClient(AddressFamily.InterNetwork))
                {
                    u.Connect(ip, port);
                    var c = Cerere(ip, port);
                    var start = DateTime.UtcNow;
                    await u.SendAsync(c, c.Length);
                    var raspuns = u.ReceiveAsync();
                    if (await Task.WhenAny(raspuns, Task.Delay(2500)) != raspuns)
                    {
                        _ = raspuns.ContinueWith(t => t.Exception, TaskContinuationOptions.OnlyOnFaulted);
                        return new StareServer();
                    }
                    var s = Citeste((await raspuns).Buffer);
                    s.ping = (int)(DateTime.UtcNow - start).TotalMilliseconds;
                    return s;
                }
            }
            catch (Exception e) when (e is SocketException || e is IOException || e is ObjectDisposedException || e is ArgumentException) { return new StareServer(); }
        }
    }
}
