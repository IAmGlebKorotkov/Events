using EventsAPI.Models;
using System.Security.Cryptography;
using System.Text;

namespace EventsAPI.Data
{
    public static class SeedData
    {
        public static void Initialize(ApplicationDbContext context)
        {
            try
            {
                if (!context.Users.Any(u => u.Role == "Deanery"))
                {
                    var deaneryUser = new User
                    {
                        Name = "Деканат",
                        Email = "deanery@university.edu",
                        PasswordHash = HashPassword("admin123"),
                        Role = "Deanery",
                        IsApproved = true 
                    };

                    context.Users.Add(deaneryUser);
                    context.SaveChanges();
                    Console.WriteLine("Deanery user created successfully");
                }
            }
            catch (Exception ex)
            {
                Console.WriteLine($"Error in SeedData: {ex.Message}");
            }
        }

        public static string HashPassword(string password)
        {
            using (var sha256 = SHA256.Create())
            {
                var hashedBytes = sha256.ComputeHash(Encoding.UTF8.GetBytes(password));
                return Convert.ToBase64String(hashedBytes);
            }
        }
    }
}