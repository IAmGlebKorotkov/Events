using System.ComponentModel.DataAnnotations;

namespace EventsAPI.Models
{
    public class EventRegistration
    {
        public Guid Id { get; set; } = Guid.NewGuid();
        
        public DateTime RegistrationDate { get; set; } = DateTime.UtcNow;
        
        [Required]
        public Guid EventId { get; set; }
        public Event Event { get; set; }
        
        [Required]
        public Guid StudentId { get; set; }
        public User Student { get; set; }
    }
}