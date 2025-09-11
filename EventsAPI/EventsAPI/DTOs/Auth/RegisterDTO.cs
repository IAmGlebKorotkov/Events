namespace EventsAPI.DTOs.Auth
{
    public class RegisterDto
    {
        public string Name { get; set; }
        public string Email { get; set; }
        public string Password { get; set; }
        public string Role { get; set; }
        public string? TelegramId { get; set; }
        public string? CompanyName { get; set; }
    }
}