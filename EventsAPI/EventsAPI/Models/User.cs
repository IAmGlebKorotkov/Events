using System.ComponentModel.DataAnnotations;

namespace EventsAPI.Models
{
    public class User
    {
        public Guid Id { get; set; } = Guid.NewGuid();
        
        [Required]
        [MaxLength(255)]
        public string Name { get; set; }
        
        [Required]
        [EmailAddress]
        [MaxLength(255)]
        public string Email { get; set; }
        
        [Required]
        public string PasswordHash { get; set; }
        
        [Required]
        [MaxLength(50)]
        public string Role { get; set; } // "Student", "Manager", "Deanery"
        
        public bool IsApproved { get; set; }
        
        [MaxLength(100)]
        public string? TelegramId { get; set; }
        
        [MaxLength(255)]
        public string? GoogleCalendarId { get; set; }
        
        public Guid? CompanyId { get; set; }
        public Company? Company { get; set; }
        
        public DateTime CreatedAt { get; set; } = DateTime.UtcNow;
    }
}