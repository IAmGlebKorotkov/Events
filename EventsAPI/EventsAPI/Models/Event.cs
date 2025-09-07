using System.ComponentModel.DataAnnotations;

namespace EventsAPI.Models
{
    public class Event
    {
        public Guid Id { get; set; } = Guid.NewGuid();
        
        [Required]
        [MaxLength(255)]
        public string Name { get; set; }
        
        public string? Description { get; set; }
        
        [Required]
        public DateTime DateTime { get; set; }
        
        [Required]
        [MaxLength(500)]
        public string Location { get; set; }
        
        [Required]
        public DateTime RegistrationDeadline { get; set; }
        
        [MaxLength(255)]
        public string? GoogleCalendarEventId { get; set; }
        
        [Required]
        public Guid CompanyId { get; set; }
        public Company Company { get; set; }
        
        [Required]
        public Guid ManagerId { get; set; }
        public User Manager { get; set; }
        
        public List<EventRegistration> Registrations { get; set; } = new();
    }
}